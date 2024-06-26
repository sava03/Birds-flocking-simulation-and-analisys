from enum import Enum, auto
import pygame as pg
from pygame.math import Vector2
from vi import Agent, Simulation
from vi.config import Config, dataclass, deserialize
from sys import exit
from numpy import abs, sqrt, ndarray
import numpy as np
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

    def change_position(self) -> None:
        self.there_is_no_escape()
        
        alignment_weight, cohesion_weight, separation_weight = self.config.weights()
        
        alignment = Vector2(0, 0)
        cohesion = Vector2(0, 0)
        separation = Vector2(0, 0)
        count = 0
        
        for other_bird, distance in self.in_proximity_accuracy():
            alignment += other_bird.move
            cohesion += other_bird.pos
            separation += self.pos - other_bird.pos
            count += 1
        
        if count > 0:
            alignment /= count
            cohesion = (cohesion / count) - self.pos - self.move  # Adjust for current velocity
            separation /= count
            
            if alignment.length() > 0:
                alignment = alignment.normalize()
            if cohesion.length() > 0:
                cohesion = cohesion.normalize()
            if separation.length() > 0:
                separation = separation.normalize()
        
        alignment *= alignment_weight
        cohesion *= cohesion_weight
        separation *= separation_weight
        
        move_vector = alignment + cohesion + separation
        
        # Divide the combined force by the bird's mass to scale it appropriately
        move_vector /= self.config.mass
        
        # Normalize the move vector to maintain a consistent speed
        if move_vector.length() > 0:
            move_vector = move_vector.normalize()
        
        # Update the bird's velocity and position
        self.move += move_vector
        self.pos += self.move * self.config.delta_time

        print(f"Alignment: {alignment}, Cohesion: {cohesion}, Separation: {separation}")
        print(f"Move Vector: {move_vector}, New Position: {self.pos}")

        
            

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
            radius=50,
            seed=1,
        )
    )
    .batch_spawn_agents(50, Bird, images=["images/bird.png"])
    .run()
)
