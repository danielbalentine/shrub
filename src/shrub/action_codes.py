from pydicom.sequence import Sequence

from src.shrub.vr_values import VR_DUMMY_VALUES, VR_EMPTY_VALUES

SQ = "SQ"


class ActionCode:
    def __init__(self, code_str: str):
        self.raw = code_str
        self.requires_uid_check = code_str.endswith("*")
        self.chain = code_str.rstrip("*").split("/")
        self.conditional = len(self.chain) > 1

        self._dispatch = {
            "D": self._replace_dummy,
            "Z": self._replace_empty,
            "X": self._remove,
            "K": self._keep,
            "C": self._clean,
            "U": self._replace_uid,
        }

    def apply(self, dataset, tag, vr):
        """Apply chain[0] to dataset[tag].

        Returns False when the walker must not recurse into the element
        (a D (dummy) Sequence, whose contents this has already handled). Returns
        None otherwise.
        """
        code = self.chain[0]
        return self._dispatch[code](dataset, tag, vr)

    def _replace_dummy(self, dataset, tag, vr):
        if vr == SQ:
            # PS3.15 §E.1.1: "the action is applicable to the Sequence and
            # all of its contents". Every element at every depth gets D
            # (dummy), with no per-tag lookup; the structure stays.
            self._dummy_items(dataset[tag].value)
            return False
        dataset[tag].value = VR_DUMMY_VALUES.get(vr)

    def _dummy_items(self, sequence):
        # TODO (decided 2026-12-03, ENTRY_POINT.md): private elements must
        # not get dummy values. Inside a D (dummy) Sequence they follow the
        # normal private rules (safe kept, the rest removed, creator rule). Today
        # this gives them, and their Private Creators, dummy values.
        # TODO (parked, ENTRY_POINT.md): VRs with no dummy value yet, such
        # as UI and the numeric VRs, get None, an empty value rather than a
        # non-zero length D (dummy) value.
        for item in sequence:
            for element in item:
                if element.VR == SQ:
                    self._dummy_items(element.value)
                else:
                    element.value = VR_DUMMY_VALUES.get(element.VR)

    def _replace_empty(self, dataset, tag, vr):
        # A fresh Sequence each time: VR_EMPTY_VALUES["SQ"] is one shared
        # instance, and every emptied Sequence would point at it.
        if vr == SQ:
            dataset[tag].value = Sequence()
        else:
            dataset[tag].value = VR_EMPTY_VALUES.get(vr)

    def _remove(self, dataset, tag, vr):  # for a Sequence, this also removes all its Items (Table E.1-1a)
        del dataset[tag]

    def _keep(self, dataset, tag, vr):
        pass  # no-op; the walker recurses into a kept Sequence

    def _clean(self, dataset, tag, vr):
        raise NotImplementedError("needs VR-aware clean-value mapping")

    def _replace_uid(self, dataset, tag, vr):
        # TODO (decided 2026-12-03, ENTRY_POINT.md): replace with a new
        # generate_uid(), via an old-to-new map that lasts for one deidentify
        # call. Needed for v0: UID (0040,A124) and Digital Signature UID
        # (0400,0100) stay U (new UID) even under Retain UIDs, and
        # basic_profile.json has both, so deidentify raises here until this
        # is done.
        raise NotImplementedError("needs per-run UID consistency cache")

    def as_str(self):
        return self.raw
