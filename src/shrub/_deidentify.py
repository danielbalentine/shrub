from typing import Callable

from pydicom.dataelem import DataElement
from pydicom.dataset import Dataset
from pydicom.tag import BaseTag, Tag
from pydicom.valuerep import VR

from src.shrub._phi_dict import BasicProfileTags
from src.shrub._safe_private_dict import SafePrivateTags
from src.shrub.action_codes import ActionCode
from src.shrub.tags import SafePrivateTag, StandardTag, TagList

# v0 default Options (ENTRY_POINT.md, 2026-12-01 and 2026-12-03). TagList
# swaps in an active Option's code over the Basic Profile code, so every
# U (new UID) row comes out as K (keep), apart from the two rows with no
# Retain UIDs value.
# TODO (decided 2026-12-03, ENTRY_POINT.md): add the three WildcardTags rows
# once WildcardTag has an ActionCode and its own apply.
_TAGLIST = TagList(["retain_safe_private_option", "retain_uids_option"])
for _key, _value in BasicProfileTags.items():
    _TAGLIST.add_tag(StandardTag(_key, _value))

# Table E.3.10-1.
_SAFE_PRIVATE_TAGS = [SafePrivateTag(key, value) for key, value in SafePrivateTags.items()]

# Private tags have no Table E.1-1 row of their own, so their actions are fixed.
_KEEP = ActionCode("K")    # safe private tags
_REMOVE = ActionCode("X")  # every other private tag

# Where an element sits: one (sequence tag, item index) pair per Sequence
# level above it. A top-level element has the empty path ().
Path = tuple[tuple[BaseTag, int], ...]

# The callback gets the Dataset that holds the element, the element, and its
# path. It returns False to stop the walk from recursing into that element,
# which it does for D (dummy) Sequences. Any other return value, including
# None, recurses.
Callback = Callable[[Dataset, DataElement, Path], bool | None]


def _walk(dataset: Dataset, callback: Callback, path: Path = ()) -> None:
    """Visit every element of `dataset`, depth first, and call `callback` on it.

    Follows pydicom's `Dataset.walk` (pydicom 3.0.2), with two changes:
    the callback also receives the element's path, and it can stop recursion
    into a Sequence by returning False.
    """
    # Snapshot the keys first, because the callback may delete elements
    # while the loop is running.
    for tag in sorted(dataset.keys()):
        element = dataset[tag]
        recurse = callback(dataset, element, path)

        # `tag in dataset` is needed because the callback may have deleted
        # the element (X, remove). Recursing would then walk a Sequence that
        # is no longer in the output.
        if recurse is False or tag not in dataset:
            continue

        # Read the element again: the callback may have replaced it.
        # Z (empty) swaps in a zero-item Sequence.
        element = dataset[tag]
        if element.VR == VR.SQ:
            for index, item in enumerate(element.value):
                _walk(item, callback, path + ((tag, index),))


def deidentify(ds: Dataset) -> dict:
    """De-identify `ds` in place and return a report of what was done.

    v0 default: Basic Profile + Retain Safe Private + Retain UIDs
    (ENTRY_POINT.md, decisions of 2026-12-01 and 2026-12-03).
    """
    report: dict = {}
    _walk(ds, lambda dataset, element, path: _process(dataset, element, path, report))

    # TODO: Private Creator pass. A creator is kept only when at least one
    # element in its block survives in the same Dataset or Item. The walk
    # can't know that until the block has been processed, so this runs after.

    return report


def _process(dataset: Dataset, element: DataElement, path: Path, report: dict) -> bool | None:
    """The `_walk` callback: find the action for one element, record it and
    apply it.

    Returns what ActionCode.apply returns: False for a D (dummy) Sequence, so
    `_walk` doesn't recurse into it, otherwise None.
    """
    if element.tag.is_private:
        return _process_private(dataset, element, path, report)

    standard_tag = _TAGLIST.find_tag(element.tag)
    if standard_tag is None:
        return None  # outside Table E.1-1: passes through, unrecorded

    _record(report, standard_tag.action.chain[0], path, element)
    recurse = standard_tag.apply(dataset)

    # A D (dummy) Sequence: ActionCode has already given its contents dummy
    # values, so _walk won't recurse. Record every element inside it, at
    # every depth, as D (dummy).
    if recurse is False:
        _record_contents(report, "D", path, element)
    return recurse


def _record_contents(report: dict, action: str, path: Path, sequence: DataElement) -> None:
    """Record every element in every item of `sequence`, at every depth."""
    for index, item in enumerate(sequence.value):
        _walk(
            item,
            lambda dataset, element, item_path: _record(report, action, item_path, element),
            path + ((sequence.tag, index),),
        )


def _process_private(dataset: Dataset, element: DataElement, path: Path, report: dict) -> bool | None:
    """Keep a private element on Table E.3.10-1, remove the rest.

    Private Creators are left for the Private Creator pass.
    """
    tag = element.tag
    if _is_private_creator(tag):
        return None

    creator = _private_creator(dataset, tag)
    is_safe = any(safe.matches(tag, creator) for safe in _SAFE_PRIVATE_TAGS)
    action = _KEEP if is_safe else _REMOVE

    _record(report, action.chain[0], path, element)
    return action.apply(dataset, tag, element.VR)


def _is_private_creator(tag: BaseTag) -> bool:
    """(gggg,0010)-(gggg,00FF) in an odd group reserve a private block."""
    return 0x0010 <= tag.element <= 0x00FF


def _private_creator(dataset: Dataset, tag: BaseTag) -> str | None:
    """The Private Creator value for private element (gggg,xxee).

    The block's creator is (gggg,00xx) in the same Dataset. None if it's
    missing, which matches no safe tag, so the element is removed.
    """
    creator_tag = Tag(tag.group, tag.element >> 8)
    if creator_tag not in dataset:
        return None
    return dataset[creator_tag].value


def _record(report: dict, action: str, path: Path, element: DataElement) -> None:
    """Add one entry to report[action]. Never store the element's value.

    Entry: {"path": ..., "tag": ..., "keyword": ...}. Private elements have
    no keyword yet (open in ENTRY_POINT.md).
    """
    raise NotImplementedError
