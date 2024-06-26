from agent_v2 import Agent_V2
import numpy as np
from typing import cast, Optional, Tuple


class Rabbit_R1(Agent_V2):

    all_rabbits_list = []

    # --------------------------
    weight: int = 1
    energy_affected: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\

    # --------------------------
    energy: int = 100
    energy_decrease: float = 0.1
    energy_cap: int = 100
    # \\\\\\\\\\\\\\\\\\\\\\\\\\

    # -------------------------- 
    hunger_threshold: float = 0.5
    hungry: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\

    # --------------------------
    p_sudden_repro: float = 0.0001
    repro_ignore_left: int = 50
    repro_ignore_threshold: int = 100
    # \\\\\\\\\\\\\\\\\\\\\\\\\\

    # --------------------------
    p_sudden_death: float = 0.0001
    killing_distance: int = 15
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 

    # --------------------------
    entity_type: str = "rabbit"

    # \\\\\\\\\\\\\\\\\\\\\\\\\\

    def change_position(self):
        """updates the movement of the fox using the logic from the diagram

        Returns:
            None
        """

        self.there_is_no_escape()

        if self.check_sudden_death() or self.starves():
            self.kill()
            Agent_V2.dead_rabbits += 1
            return None

        if self.can_repro():
            if self.check_sudden_repro():
                self.reproduce()
                Agent_V2.reproduced_rabbits += 1
                return None

        self.update_ignore_timer()

        self.drain_energy()

        # detect and flee from nearby foxes
        # --------------------------
        nearest_threat: Optional[Tuple[Agent_V2, float]] = None
        for entity, dist in self.in_proximity_accuracy():
            entity = cast(Agent_V2, entity)
            if entity.of_type() == "fox":
                if nearest_threat is None or nearest_threat[1] > dist:
                    nearest_threat = (entity, dist)

        if nearest_threat is not None:
            self.move_away_from(threat=nearest_threat[0])
            return None
        # \\\\\\\\\\\\\\\\\\\\\\\\\\ 

        if self.is_hungry():
            self.hunt_entity_rabbit("grass")
        elif self.can_repro():
            self.look_for_partner_rabbit(backup_entity="grass")
        else:
            self.hunt_entity_rabbit("grass")

        all_rabbits = 15 + Agent_V2.reproduced_rabbits - Agent_V2.dead_rabbits
        Rabbit_R1.all_rabbits_list.append(all_rabbits)
        print("Reproduced Rabbits: ", Agent_V2.reproduced_rabbits)
        print("Dead Rabbits: ", Agent_V2.dead_rabbits)
        print("All Rabbits: ", all_rabbits)
        print("---------------------------------------")

        return None


class Rabbit_R1_EA(Rabbit_R1):
    energy_affected: bool = True
