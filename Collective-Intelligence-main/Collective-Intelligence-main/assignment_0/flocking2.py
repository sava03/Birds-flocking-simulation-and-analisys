from enum import Enum, auto
import pygame as pg
from pygame.math import Vector2
from vi import Agent, Simulation
from vi.config import Config, dataclass, deserialize
import numpy as np
from typing import Union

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

n_neighbors: int = 30
class Bird(Agent):
    config: FlockingConfig
    mode: str = "wandering" # wandering, joining, still, leaving
    n_frames: int = 0 # keeps track of time since change in movement
    threshhold: int = 25
    borders_crossed : int = 0
    at_border: bool = False
    
    def adjust_speed(self, vector: Vector2, top_speed: Union[int, float]) -> Vector2:
        if vector.length() > top_speed:
            vector = vector.normalize()
            vector *= top_speed
            return vector
        return vector
    
    def change_position(self) -> None:
        # Pac-man-style teleport to the other end of the screen when trying to escape
        
        # sleep(0.1)
        #END CODE -----------------
        
        self.move += Vector2(np.random.normal(0, 0.1), np.random.normal(0,0.1))
        mv = self.move
        self.move = self.adjust_speed(mv,  self.config.movement_speed)
        self.pos += self.move
        
    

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
            movement_speed=3,
            radius=50,
            seed=5,
        )
    )
    .batch_spawn_agents(30, Bird, images=["images/bird.png"])
    .spawn_site("images/small_transparent_circle.png", 300, 200)
    .run()
)
