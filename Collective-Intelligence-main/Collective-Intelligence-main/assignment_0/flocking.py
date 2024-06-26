from enum import Enum, auto
import pygame as pg
from pygame.math import Vector2
from vi import Agent, Simulation
from vi.config import Config, dataclass, deserialize
from sys import exit
from numpy import abs, sqrt, ndarray
import numpy as np
from time import sleep
@deserialize
@dataclass
class FlockingConfig(Config):
    # You can change these for different starting weights
    alignment_weight: float = 0.5
    cohesion_weight: float = 0.5
    separation_weight: float = 0.5

    # These should be left as is.
    delta_time: float = 0.5                                   # To learn more https://gafferongames.com/post/integration_basics/ 
    mass: int = 20                                            

    def weights(self) -> tuple[float, float, float]:
        return (self.alignment_weight, self.cohesion_weight, self.separation_weight)

global_index: int = 0 

class Bird(Agent):
    config: FlockingConfig
    def get_alignment_weigths(self) -> float :
        return self.config.alignment_weight

    def change_position(self) -> None:
        # Pac-man-style teleport to the other end of the screen when trying to escape
        self.there_is_no_escape()
        #YOUR CODE HERE -----------
        alignment_weight, cohesion_weight, separation_weight = self.config.weights()
        
        n_neighbors: int = 0
        avg_velocity : Vector2 = Vector2()
        avg_distance : Vector2 = Vector2()
        avg_position : Vector2 = Vector2()
        
        # 0. get info about state/other boids
        for boid, _ in self.in_proximity_accuracy():
            
            avg_distance += (self.pos - boid.pos)
            avg_velocity += boid.move
            avg_position += boid.pos
            
            n_neighbors+=1
            
        if n_neighbors > 0:
            avg_velocity = (1/n_neighbors) * avg_velocity
            avg_distance = (1/n_neighbors) * avg_distance
            avg_position = (1/n_neighbors) * avg_position
            
            alignment: Vector2 = avg_velocity - self.move
            seperation: Vector2 = avg_distance.copy()
            cohesion: Vector2 = avg_position - self.pos - self.move
            
            alignment *= alignment_weight
            seperation *= separation_weight
            cohesion *= cohesion_weight
            
            total_movement_vector: Vector2 = (alignment + seperation + cohesion)# /self.config.mass
            
            print(f"total forces: {total_movement_vector}")
            print(f"old move: {self.move}, new move: {self.move + total_movement_vector}")
            print("-"*25)
            print(f"length old move: {self.move.length()}, length new move: {(self.move + total_movement_vector).length()}")
            print("-"*25)
            self.move += total_movement_vector
            
            sleep(0.5)
            self.pos = self.pos + self.move * self.config.delta_time
            
        #END CODE ----------------
        else:
            self.move = self.move
            self.pos = self.pos + self.move
        
        print(f"direction: {self.move.angle_to(Vector2(1,0))}")
        print(f"movement vector: {self.move}, and length: {sqrt(self.move * self.move)}")
        sleep_time = 0.1
        #sleep(sleep_time)
        
            

class Selection(Enum):
    ALIGNMENT = auto()
    COHESION = auto()
    SEPARATION = auto()


class FlockingLive(Simulation):
    selection: Selection = Selection.ALIGNMENT
    config: FlockingConfig

    def handle_event(self, by: float):
        if self.selection == Selection.ALIGNMENT:
            self.config.alignment_weight += by
        elif self.selection == Selection.COHESION:
            self.config.cohesion_weight += by
        elif self.selection == Selection.SEPARATION:
            self.config.separation_weight += by

    def before_update(self):
        super().before_update()

        # event handler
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

        a, c, s = self.config.weights()
        print(f"A: {a:.1f} - C: {c:.1f} - S: {s:.1f}")


(
    FlockingLive(
        FlockingConfig(
            image_rotation=True,
            movement_speed=1,
            radius=500,
            seed=1,
        )
    )
    .batch_spawn_agents(2, Bird, images=["images/bird.png"])
    .run()
)
