from pydicom.dataset import Dataset
from pydicom.tag import Tag

from src.shrub._dicom_dict import DicomDictionary
from src.shrub._phi_dict import BasicProfileTags
from src.shrub._safe_private_dict import SafePrivateTags
from src.shrub.action_codes import ActionCode
from src.shrub.tags import SafePrivateTag, StandardTag, TagList

_SERIES_DESCRIPTION = 0x0008103E

# v0 defaults: Basic Profile + Retain Safe Private + Retain UIDs + Clean Descriptors
_TAGLIST = TagList(["retain_safe_private_option", "retain_uids_option", "clean_descriptors_option"])
for _key, _value in BasicProfileTags.items():
    _tag = StandardTag(_key, _value)
    if _key == _SERIES_DESCRIPTION:
        _tag.modes["clean_desc"] = "K"  # Shrub keeps it under Clean Descriptors
    _TAGLIST.add_tag(_tag)

_SAFE_PRIVATE_TAGS = [SafePrivateTag(key, value) for key, value in SafePrivateTags.items()]

_KEEP = ActionCode("K")
_REMOVE = ActionCode("X")


def deidentify(ds: Dataset) -> dict:
    """De-identify `ds` in place and return a report of what was done."""
    report = {}
    _walk(ds, lambda dataset, element, path: _process(dataset, element, path, report))
    return report


def _walk(dataset, callback, path=()):
    """Call `callback(dataset, element, path)` on every element, depth first.

    The callback returns False to stop recursion into that element.
    `path` holds one (sequence tag, item index) pair per level above `dataset`.
    """
    for tag in sorted(dataset.keys()):  # a copy, because the callback can delete elements
        element = dataset[tag]
        recurse = callback(dataset, element, path)

        if recurse is False or tag not in dataset:
            continue
        if element.VR == "SQ":
            for index, item in enumerate(element.value):
                _walk(item, callback, path + ((tag, index),))


def _process(dataset, element, path, report):
    """Find, record and apply the action for one element. Returns False to stop recursion."""
    if element.tag.is_private:
        return _process_private(dataset, element, path, report)

    standard_tag = _TAGLIST.find_tag(element.tag)
    if standard_tag is None:
        return None  # not in Table E.1-1, so it passes through

    _record(report, standard_tag.action.chain[0], path, element)
    recurse = standard_tag.apply(dataset)
    if recurse is False:
        _record_dummy_contents(report, path, element)
    return recurse


def _record_dummy_contents(report, path, sequence):
    """Record every element inside a D (dummy) Sequence, at every depth."""
    for index, item in enumerate(sequence.value):
        _walk(
            item,
            lambda dataset, element, item_path: _record(report, "D", item_path, element),
            path + ((sequence.tag, index),),
        )


def _process_private(dataset, element, path, report):
    """Keep a private element on Table E.3.10-1 and remove the rest. Skips Private Creators."""
    tag = element.tag
    if 0x0010 <= tag.element <= 0x00FF:  # a Private Creator
        return None

    creator = _private_creator(dataset, tag)
    is_safe = any(safe.matches(tag, creator) for safe in _SAFE_PRIVATE_TAGS)
    action = _KEEP if is_safe else _REMOVE

    _record(report, action.chain[0], path, element)
    return action.apply(dataset, tag, element.VR)


def _private_creator(dataset, tag):
    """Return the Private Creator of private element (gggg,xxee), or None if it's missing."""
    creator_tag = Tag(tag.group, tag.element >> 8)
    if creator_tag in dataset:
        return dataset[creator_tag].value
    return None


def _record(report, action, path, element):
    """Add {"path", "tag", "keyword"} for `element` to report[action], never its value."""
    if action not in report:
        report[action] = []

    entry = DicomDictionary.get(element.tag)  # Shrub's edition, not pydicom's
    keyword = entry[4] if entry else ""
    report[action].append({"path": path, "tag": element.tag, "keyword": keyword})
