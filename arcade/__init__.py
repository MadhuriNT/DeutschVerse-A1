from pathlib import Path
import streamlit.components.v1 as components
_component=components.declare_component("deutschverse_interactive",path=str(Path(__file__).parent/"frontend"))
def interactive(mode, key, **kwargs):
    return _component(mode=mode,key=key,default=None,**kwargs)
