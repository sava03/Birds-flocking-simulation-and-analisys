from enum import Enum, auto
import pygame as pg
from pygame.math import Vector2
from vi import Agent, Simulation
from vi.config import Config, dataclass, deserialize
import numpy as np
from typing import Union
from helpers import *
@deserialize
@dataclass
class FlockingConfig(Config):
    # You can change these for different starting weights
    alignment_weight: float = 0.5
    cohesion_weight: float = 0.01
    separation_weight: float = 0.2

    # These should be left as is.
    delta_time: float = 0.5                                   # To learn more https://gafferongames.com/post/integration_basics/ 
    mass: int = 20                                            

    def weights(self) -> tuple[float, float, float]:
        return (self.alignment_weight, self.cohesion_weight, self.separation_weight)




class Bird(Agent):
    config: FlockingConfig
    mode: str = "wandering"         # wandering, joining, still, leaving
    movement_frames: int = 0        
    movement_threshhold: int = 25
    
    wait_frames: int = 0
    wait_threshold: int = 25 
    
    old_ratio: float 
    scaling_factor: float = 4
    threshold = 0.1
    
    def change_position(self) -> None:

        self.there_is_no_escape()
        
        # if wandering around
        # -------------------------------------------
        if self.mode == "wandering":
            if self.on_site():
                self.mode = "joining"
                self.movement_frames = 0
                self.wait_frames = 0
           
            self.move = perform_basic_move(movement_vector=self.move, top_speed= self.config.movement_speed)
            self.pos += self.move
            return None
        # ||||||||||||||||||||||||||||||||||||||||||||
        
        
        # if joining:
        # -------------------------------------------
        if self.mode == "joining":  # let agent get deeper into circle before stopping
            if self.movement_frames != self.movement_threshhold:
                self.movement_frames +=1
                self.move = perform_basic_move(movement_vector=self.move, top_speed= self.config.movement_speed)
                self.pos += self.move
                
                if not self.on_site:
                    self.movement_frames = 0
                    self.mode = "wandering"
                return None
            else:
                self.mode = "still"
            
        # ||||||||||||||||||||||||||||||||||||||||||||
        
        # if still:
        # -------------------------------------------
        if self.mode == "still":    # calculate whether it is worth staying or not and act on that
            if not self.on_site():
                self.mode = "wandering"
                return None
            if self.wait_frames == self.wait_threshold:
                new_ratio: float = get_ratio(self, n_agents)
                staying: bool = make_decision(old_ratio= self.old_ratio, 
                                              new_ratio=new_ratio, 
                                              scaling_factor= self.scaling_factor, 
                                              threshold= self.threshold)
                
                if staying:     # if staying, await another interval
                    self.wait_frames = 0
                    return None
                else:   # otherwise leave
                    self.mode = "leaving"
                    self.wait_frames = 0
                    self.movement_frames = 0
                    return None
                
            if self.wait_frames == 0:   # wait here while in interval
                self.old_ratio = get_ratio(self, n_agents)
            self.wait_frames += 1
            return None
        # ||||||||||||||||||||||||||||||||||||||||||||
        
        # if leaving:
        # -------------------------------------------
        if self.mode == "leaving":    # cleave the zone if that decision has been made
            self.move = perform_basic_move(movement_vector=self.move, top_speed=self.config.movement_speed)
            self.pos += self.move
                
            if not self.on_site():
                self.mode = "wandering"
        # ||||||||||||||||||||||||||||||||||||||||||||




  
    

class Selection(Enum):
    ALIGNMENT = auto()
    COHESION = auto()
    SEPARATION = auto()


class FlockingLive(Simulation):
    selection: Selection = Selection.ALIGNMENT
    config: FlockingConfig
    frame: int = 0
    def handle_event(self, by: float):
        if self.selection == Selection.ALIGNMENT:
            self.config.alignment_weight += by
        elif self.selection == Selection.COHESION:
            self.config.cohesion_weight += by
        elif self.selection == Selection.SEPARATION:
            self.config.separation_weight += by

    def before_update(self):
        super().before_update()
        
        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_UP:
                    self.handle_event(by=0.1)
                elif event.key == pg.K_DOWN:
                    self.handle_event(by=-0.1)
                elif event.key == pg.K_1:
                    self.selection = Selection.ALIGNMENT
                elif event.key == pg.K_2:
                    self.selection = Selection.COHESION
                elif event.key == pg.K_3:
                    self.selection = Selection.SEPARATION

        print(self.frame)
        self.frame += 1
        
    

n_agents: int = 120
"""(
    FlockingLive(
        FlockingConfig(
            image_rotation=True,
            movement_speed=6,
            radius=150,
            seed=20,
        )
    )
    .batch_spawn_agents(n_agents, Bird, images=["images/bird.png"])
    .spawn_site("images/bubble-full.png", 300, 200)
    .spawn_site("images/bubble-full.png", 500, 500)
    .run()
)"""


