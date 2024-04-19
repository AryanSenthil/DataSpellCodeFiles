from di2008 import Di2008, AnalogPort, RatePort
from decimal import Decimal

class DataqSingleton:
    instance = None

    @classmethod
    def get_instance(cls):
        if cls.instance is None:
            cls.instance = Di2008()
        return cls.instance
#%%

#%%
