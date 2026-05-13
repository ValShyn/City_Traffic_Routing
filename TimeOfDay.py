from enum import Enum

class TimeOfDay(Enum):

    RANO = (3, 1.0)
    POPOLUDNIE = (4, 1.0)
    WIECZOR = (5, 1.0)
    NOC = (4, 0.75)

    @property
    def col_index(self) -> int:
        return self.value[0]
    
    @property
    def multiplier(self) -> float:
        return self.value[1]

