from agent_v2 import Agent_V2
import numpy as np
class Fox(Agent_V2):

    all_fox_list = []
    # --------------------------
    weight: int = 1
    acc_factor: int = 1.3
    energy_affected: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
    
    
    # --------------------------
    energy: float = 150.0
    energy_decrease: float = 0.1
    energy_cap: int = 200
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # -------------------------- 
    hunger_threshold: float = 0.7
    hungry: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # --------------------------
    p_sudden_repro: float = 0.0001
    repro_ignore_left: int = 100
    repro_ignore_threshold: int = 500
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # --------------------------
    p_sudden_death: float = 0.0001
    killing_distance: int = 50
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
    
    # --------------------------
    entity_type: str = "fox"
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
    
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        
    
    def of_type(self) -> str:
        return "fox"
    
    
    def change_position(self) -> None:
        """updates the movement of the fox using the logic from the diagram

        Returns:
            None
        """
        self.there_is_no_escape()
        
        if self.check_sudden_death() or self.starves():
            self.kill()
            Agent_V2.dead_fox += 1
            return None
        
        self.update_ignore_timer()
        
        if self.can_repro():
            if self.check_sudden_repro():
                self.reproduce()
                Agent_V2.reproduced_fox += 1
                return None
            
        self.drain_energy()
        
        if self.is_hungry():
            self.hunt_entity_fox("rabbit")
        elif self.can_repro():
            self.look_for_partner_fox(backup_entity="rabbit")
        else:
            self.hunt_entity_fox("rabbit")

        all_fox = 10 + Agent_V2.reproduced_fox - Agent_V2.dead_fox
        Fox.all_fox_list.append(all_fox)
        print("Reproduced Foxes: ", Agent_V2.reproduced_fox)
        print("Dead Foxes: ", Agent_V2.dead_fox)
        print("All Foxes: ", all_fox)
        print("...")

            
            
            
            
        
        
class Fox_EA(Fox):
    energy_affected: bool = True
    energy: int = 60
    energy_cap: int = 100

        
        