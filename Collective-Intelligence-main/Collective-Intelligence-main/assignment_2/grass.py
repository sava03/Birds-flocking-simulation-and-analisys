from agent_v2 import Agent_V2
import numpy as np

class Grass(Agent_V2):
    # --------------------------
    weight: int = 0
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
    
    # --------------------------
    energy: int = 40
    energy_decrease: float = 0.1
    energy_cap: int = 100
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # -------------------------- 
    hunger_threshold: float = 0.5
    hungry: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # --------------------------
    p_sudden_repro: float = 0.00
    repro_ingore_left: int = 0
    repro_ignore_threshold: int = 100
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # --------------------------
    p_sudden_death: float = 0.001
    killing_distance: int = 50
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
    
    # --------------------------
    entity_type: str = "grass"
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
    
    def change_position(self):
        return None