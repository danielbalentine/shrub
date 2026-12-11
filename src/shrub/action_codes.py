from pydicom.sequence import Sequence

from src.shrub.vr_values import VR_DUMMY_VALUES, VR_EMPTY_VALUES

SQ = "SQ"


class ActionCode:
    def __init__(self, code_str: str):
        self.raw = code_str
        self.chain = code_str.rstrip("*").split("/")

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

        Returns False for a D (dummy) Sequence, so the walker doesn't recurse into it.
        """
        code = self.chain[0]
        return self._dispatch[code](dataset, tag, vr)

    def _replace_dummy(self, dataset, tag, vr):
        if vr == SQ:
            self._dummy_items(dataset[tag].value)
            return False
        dataset[tag].value = VR_DUMMY_VALUES.get(vr)

    def _dummy_items(self, sequence):
        """Give every element in every Item a dummy value, at every depth."""
        for item in sequence:
            for element in item:
                if element.VR == SQ:
                    self._dummy_items(element.value)
                else:
                    element.value = VR_DUMMY_VALUES.get(element.VR)

    def _replace_empty(self, dataset, tag, vr):
        if vr == SQ:
            dataset[tag].value = Sequence()  # a new one each time, not a shared instance
        else:
            dataset[tag].value = VR_EMPTY_VALUES.get(vr)

    def _remove(self, dataset, tag, vr):  # for a Sequence, also removes its Items
        del dataset[tag]

    def _keep(self, dataset, tag, vr):
        pass  # the walker recurses into a kept Sequence

    def _clean(self, dataset, tag, vr):
        raise NotImplementedError("needs VR-aware clean-value mapping")

    def _replace_uid(self, dataset, tag, vr):
        raise NotImplementedError("needs per-run UID consistency cache")

    def as_str(self):
        return self.raw
