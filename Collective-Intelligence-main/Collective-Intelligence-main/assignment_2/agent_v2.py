from vi import Agent, Simulation, Config
from pygame import Vector2
import numpy as np
from typing import cast, Optional, Tuple
from sys import path
path.append("/home/alex/Documents/GitHub/Collective-Intelligence/")
# from fox import *
# from rabbit import *
from helpers import *


class Agent_V2(Agent):
    """This basically is a slightly revised version of the Agent class with some added methods 
        that will get used by multiple types of agents in assignment 2.
    """



    all_rabbits = 0
    reproduced_rabbits = 0
    dead_rabbits = 0

    all_fox = 0
    reproduced_fox = 0
    dead_fox = 0



    # --------------------------
    weight: int = 1
    energy_affected: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
    
    # --------------------------
    energy: int = 100
    energy_decrease: float = 0.1
    energy_cap: int = 100
    acc_factor: float = 1.0
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # -------------------------- 
    hunger_threshold: float = 0.5
    hungry: bool = False
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # --------------------------
    p_sudden_repro: float = 0.01
    repro_ignore_left: int = 50
    repro_ignore_threshold: int = 100
    repro_distance: int = 10
    # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
    # --------------------------
    p_sudden_death: float = 0.05
    killing_distance: int = 50
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
    
    # --------------------------
    entity_type: str = "agent_v2"
    # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
    
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if np.random.random() < 0.5:
            self.sex = "male"
        else:
            self.sex = "female"
    
    def of_type(self) -> str:
        return self.entity_type
    
    def is_hungry(self) -> bool:
        """shows whether agent is hungry

        Returns:
            bool: boolean value showing whether agent is hungry or not
        """        
        
        return self.energy/self.energy_cap < self.hunger_threshold
    
    def can_repro(self) -> bool:
        """shows whether agent can reproduce again

        Returns:
            bool: boolean value showing whether agent can reproduce again
        """        
        return self.repro_ignore_left <= 0
    
    
    def check_sudden_repro(self) -> bool:
        """checks whether agent should reproduce all of a sudden, asexually

        Returns:
            bool: tells that
        """        
        if np.random.random() < self.p_sudden_repro:
            return True
        return False
        
    def drain_energy(self) -> None:
        """drains energy for one tick
        """        
        self.energy -= self.energy_decrease
        if self.energy < 0:
            self.energy = 0
            
    def starves(self) -> bool:
        """checks whether an agent should die due to starving

        Returns:
            bool: boolean value depicting whether an agent should die or not.
        """        
        
        return self.energy == 0
    
    
    def scale_move_by_energy(self) -> None:
        """adjusts the length of the movement vector by enforcing another top-speed based on the agent's relative amount of energy left.
        Low energy will reduce the agent to crippling speeds whereas high speed will barely affect the agent. The formula is negatively exponential
        """        
        
        limit = ((((self.energy_cap - self.energy)/self.energy_cap) **2) * -1) + 1
        
        if self.move.length() > limit * self.config.movement_speed:
            self.move = self.move.normalize() * limit * self.config.movement_speed
            
        return None
    
    def make_ordinary_move(self, mean: float = 0, std_dev: float = 0.2) -> None:
        """function that automates the performing of an ordinary move.
        AKA, introducing some noise to move for the most part, and adding it to pos

        Args:
            mean (float, optional): _description_. Defaults to 0.
            std_dev (float, optional): _description_. Defaults to 0.2.
        """       
        self.there_is_no_escape() 
        self.move += Vector2(np.random.normal(mean, std_dev), np.random.normal(mean, std_dev))
        
        if self.move.length() > self.config.movement_speed:
                self.move= self.move.normalize() * self.config.movement_speed * self.acc_factor
        if self.energy_affected:
            self.scale_move_by_energy()        
        self.pos += self.move
        return None
    
    def move_away_from(self, threat: Agent) -> None:
        """function that automates the moving away from a particular thing

        Args:
            threat (Agent): agent-like thing we want to move away from
        """        
        
        # gets position it needs to get away from and incorporates that into self.move
        # --------------------------
        threat_pos = threat.pos.copy()
        diff = self.pos - threat_pos
        self.move +=  adjust_speed(diff, self.config.movement_speed)/self.weight
        self.move = adjust_speed(self.move, self.config.movement_speed * self.acc_factor)
        # \\\\\\\\\\\\\\\\\\\\\\\\\\
            
        if self.energy_affected:
            self.scale_move_by_energy()
          
        self.pos += self.move
        return None
    
    def move_towards(self, target: Agent) -> None:
        """function that automates the moving towards a particular thing
        
        Args:
            target (Agent): target/agent we want to move towards
        """                
        
        # gets position of where it has to go and incorporates that into self.move
        # --------------------------
        target_pos = target.pos.copy()
        diff = self.pos - target_pos
        diff = diff.normalize() * self.config.movement_speed
        self.move += -1 * (diff/self.weight)
        self.move = adjust_speed(self.move, self.config.movement_speed * self.acc_factor)
        # \\\\\\\\\\\\\\\\\\\\\\\\\\
        
        if self.energy_affected:
            self.scale_move_by_energy()
        
        self.pos += self.move
        return None
    
    def check_sudden_death(self) -> bool:
        """checks whether the agent suddenly dies

        Returns:
            bool: _description_
        """        
        decision: float = np.random.random()
        if decision < self.p_sudden_death:
            return True
        else:
            return False
        
    def update_ignore_timer(self) -> None:
        if self.repro_ignore_left > 0:
            self.repro_ignore_left -= 1
        return None
        
    def hunt_entity_fox(self, entity_type: str) -> None:
        """makes agent prioritize killing/homing in on other agents of a given type.
        If this is not possible, the agent will just perform an ordinary move.

        Args:
            entity_type (str): _description_

        Returns:
            _type_: _description_
        """        
        best_target: Optional[Tuple[Agent_V2, float]] = None
        
        # loop over all entities in sight
        # --------------------------       
        for entity, dist in self.in_proximity_accuracy():
            entity = cast(Agent_V2, entity)
            if entity.of_type() == entity_type:
                
                # find the best target if possible
                # --------------------------
                if best_target is None or best_target[1] > dist:
                    best_target = (entity, dist)
                else:
                    continue
                # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
        # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
        
        # if no targets found, make regular move
        # --------------------------
        if best_target is None:
            self.make_ordinary_move()
            return None
        # \\\\\\\\\\\\\\\\\\\\\\\\\\ 
        
        # otherwise start homing in on target or kill it
        # --------------------------
        else:
            
            if best_target[1] < self.killing_distance:
                # kill
                # --------------------------
                best_target[0].kill()

                Agent_V2.dead_rabbits += 1

                self.energy = self.energy_cap
                # \\\\\\\\\\\\\\\\\\\\\\\\\\
            else:
                # home in
                # --------------------------
                self.move_towards(best_target[0])
                # \\\\\\\\\\\\\\\\\\\\\\\\\\
        return None
        # \\\\\\\\\\\\\\\\\\\\\\\\\\

    def hunt_entity_rabbit(self, entity_type: str) -> None:
        """makes agent prioritize killing/homing in on other agents of a given type.
        If this is not possible, the agent will just perform an ordinary move.

        Args:
            entity_type (str): _description_

        Returns:
            _type_: _description_
        """
        best_target: Optional[Tuple[Agent_V2, float]] = None

        # loop over all entities in sight
        # --------------------------
        for entity, dist in self.in_proximity_accuracy():
            entity = cast(Agent_V2, entity)
            if entity.of_type() == entity_type:

                # find the best target if possible
                # --------------------------
                if best_target is None or best_target[1] > dist:
                    best_target = (entity, dist)
                else:
                    continue
                # \\\\\\\\\\\\\\\\\\\\\\\\\\
        # \\\\\\\\\\\\\\\\\\\\\\\\\\

        # if no targets found, make regular move
        # --------------------------
        if best_target is None:
            self.make_ordinary_move()
            return None
        # \\\\\\\\\\\\\\\\\\\\\\\\\\

        # otherwise start homing in on target or kill it
        # --------------------------
        else:

            if best_target[1] < self.killing_distance:
                # kill
                # --------------------------
                best_target[0].kill()



                self.energy = self.energy_cap
                # \\\\\\\\\\\\\\\\\\\\\\\\\\
            else:
                # home in
                # --------------------------
                self.move_towards(best_target[0])
                # \\\\\\\\\\\\\\\\\\\\\\\\\\
        return None
        # \\\\\\\\\\\\\\\\\\\\\\\\\\
            
    def look_for_partner_rabbit(self, backup_entity: str) -> None:
        
        # look for potential partners
        # --------------------------
        closest_partner: Optional[Tuple[Agent_V2, float]] = None
        for entity, dist in self.in_proximity_accuracy():
            if entity.of_type() == self.of_type() and self.sex != entity.sex and entity.can_repro(): # same type, different sex, can repro
                if closest_partner is None or dist < closest_partner[1]:    # only make closest is closest/ no partner yet
                    closest_partner = (entity, dist)
        # \\\\\\\\\\\\\\\\\\\\\\\\\\      
                    
        # get to closest partner/reproduce if possible
        # -------------------------- 
        if closest_partner:
            if closest_partner[1] < self.repro_distance:
                self.repro_ignore_left = self.repro_ignore_threshold                                # reset repro_ignore
                closest_partner[0].repro_ignore_left = closest_partner[0].repro_ignore_threshold    # reset repro_ignore
                self.reproduce()

                Agent_V2.reproduced_rabbits += 1


            else:
                self.move_towards(closest_partner[0])
        else:
            self.hunt_entity_rabbit(entity_type=backup_entity)
        # \\\\\\\\\\\\\\\\\\\\\\\\\\ 

        return None



    def look_for_partner_fox(self, backup_entity: str) -> None:

        # look for potential partners
        # --------------------------
        closest_partner: Optional[Tuple[Agent_V2, float]] = None
        for entity, dist in self.in_proximity_accuracy():
            if entity.of_type() == self.of_type() and self.sex != entity.sex and entity.can_repro():  # same type, different sex, can repro
                if closest_partner is None or dist < closest_partner[1]:  # only make closest is closest/ no partner yet
                    closest_partner = (entity, dist)
        # \\\\\\\\\\\\\\\\\\\\\\\\\\

        # get to closest partner/reproduce if possible
        # --------------------------
        if closest_partner:
            if closest_partner[1] < self.repro_distance:
                self.repro_ignore_left = self.repro_ignore_threshold  # reset repro_ignore
                closest_partner[0].repro_ignore_left = closest_partner[0].repro_ignore_threshold  # reset repro_ignore
                self.reproduce()

                Agent_V2.reproduced_fox += 1


            else:
                self.move_towards(closest_partner[0])
        else:
            self.hunt_entity_fox(entity_type=backup_entity)
        # \\\\\\\\\\\\\\\\\\\\\\\\\\

        return None



        
            

"""sim = Simulation(config=Config(image_rotation=True, movement_speed=3, print_fps=True, radius=100))
# sim.spawn_agent(agent_class=Agent_V2, images=["images/bird.png"])
sim.batch_spawn_agents(count=3, agent_class=Agent_V2, images=["images/bird.png"])
sim.run() """           


