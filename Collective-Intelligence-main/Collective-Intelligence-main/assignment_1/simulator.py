from enum import Enum, auto
import pygame as pg
from pygame.math import Vector2
from vi import Agent, Simulation, HeadlessSimulation
from vi.config import Config, dataclass, deserialize
import numpy as np
from typing import Union, Dict, Iterable, List
from helpers import *
from ass1 import Bird
import pandas as pd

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
    
    frame: int = 0                                        

    def weights(self) -> tuple[float, float, float]:
        return (self.alignment_weight, self.cohesion_weight, self.separation_weight)

    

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

        a, c, s = self.config.weights()
        print(f"A: {a:.1f} - C: {c:.1f} - S: {s:.1f}")
        
    def after_update(self):
        # Draw everything to the screen
        self._all.draw(self._screen)

        if self.config.visualise_chunks:
            self.__visualise_chunks()

        # Update the screen with the new image
        pg.display.flip()

        self._clock.tick(self.config.fps_limit)

        current_fps = self._clock.get_fps()
        if current_fps > 0:
            self._metrics.fps._push(current_fps)

            if self.config.print_fps:
                print(f"FPS: {current_fps:.1f}")

        print(f"time: {self.frame}")
        self.frame += 1

n_agents: int = 100


class TrackerSimulation(HeadlessSimulation):
    status_dict: Dict[int, Dict[str, int]] = {}
    frame: int = 0
    best_aggregate_ratio: float
    def after_update(self) -> None:
        # print(f"time: {self.frame}")
        self.frame += 1
        
        
                
        """print(f"wandering agents: {wandering_agents}")
        print(f"site 0 agents: {site_0_agents}")
        print(f"site 1 agents: {site_1_agents}")
        print('-'*25)"""
        
        if self.frame % 100 == 0 or self.frame == self.config.duration:
            site_0_agents: int = 0
            site_1_agents: int = 0
            wandering_agents: int = 0
            for agent in self._agents:
                x: Agent = agent
                if x.on_site():
                    if x.on_site_id() == 0:
                        site_0_agents += 1
                    else:
                        site_1_agents += 1
                else:
                    wandering_agents +=1
            
            self.status_dict[self.frame] = {"wandering agents": wandering_agents, 
                                     "site 0 agents": site_0_agents, 
                                     "site 1 agents": site_1_agents}
            
            if self.frame == self.config.duration:
                best_site_agents: int 
                if site_1_agents > site_0_agents:
                    best_site_agents = site_1_agents
                else:
                    best_site_agents = site_0_agents
                
                self.best_aggregate_ratio = best_site_agents / (wandering_agents + site_0_agents + site_1_agents)

        
        

def run_simulation(speed: Union[float, int] = 6, radius: int = 150, seed = np.random.randint(0,10**4), duration: int = 5000, n_agents: int = 60, file_name: str = None) -> None:
    """function that runs a simulation once

    Args:
        speed (Union[float, int], optional): _description_. Defaults to 6.
        radius (int, optional): _description_. Defaults to 150.
        seed (_type_, optional): _description_. Defaults to np.random.randint(0,10**20).
        duration (int, optional): _description_. Defaults to 5000.
    """    
   
    a = TrackerSimulation(
    FlockingConfig(
        image_rotation=True,
        movement_speed=speed,
        radius=radius,
        seed=seed,
        duration=duration
            )
        ) 
    
    a.batch_spawn_agents(n_agents, Bird, images=["images/bird.png"])
    a.spawn_site("images/small_transparent_circle.png", 300, 200)
    a.spawn_site("images/small_transparent_circle.png", 500, 500)
    a.run()
        
    print(a.status_dict)
    if file_name is None:
        return None
    else:
        df = pd.DataFrame(data=a.status_dict)
        df.to_csv(path_or_buf=file_name)
    return None
        
        
def run_simulation2(speed: Union[float, int] = 6, radius: int = 150, seed = np.random.randint(0,10**4), duration: int = 5000, n_agents: int = 60, file_name: str = None) -> float:
    """function that runs a simulation once

    Args:
        speed (Union[float, int], optional): _description_. Defaults to 6.
        radius (int, optional): _description_. Defaults to 150.
        seed (_type_, optional): _description_. Defaults to np.random.randint(0,10**20).
        duration (int, optional): _description_. Defaults to 5000.
    """    
   
    a = TrackerSimulation(
    FlockingConfig(
        image_rotation=True,
        movement_speed=speed,
        radius=radius,
        seed=seed,
        duration=duration
            )
        ) 
    
    a.batch_spawn_agents(n_agents, Bird, images=["images/bird.png"])
    a.spawn_site("images/small_transparent_circle.png", 300, 200)
    a.spawn_site("images/small_transparent_circle.png", 500, 500)
    a.run()
        
    return a.best_aggregate_ratio

def run_experiment(n_trials: int = 50, n_agent_list: List[int] = [10, 20, 30, 60, 100, 150, 250], speed: Union[float, int] = 6, radius: int = 150, seed = np.random.randint(0,10**4), duration: int = 5000, n_agents: int = 60, file_name: str = None) -> None:
    verbose: bool = True
    best_gatherings: Dict[int, List[float]] = {}
    for attempt in range(1, n_trials+1):
        for n_agents in n_agent_list:
            ratio = run_simulation2(speed=speed, radius=radius, duration=duration, n_agents=n_agents, file_name=file_name)
            if n_agents not in best_gatherings:
                best_gatherings[n_agents] = [ratio]
            else:
                temp_list = best_gatherings[n_agents] 
                temp_list.append(ratio)
                best_gatherings[n_agents] = temp_list
            if verbose:
                print(f"simulation {attempt} for {n_agents} agents done")
    for n in best_gatherings:
        print(f"{n} agents: best score: {best_gatherings[n]}")
    df = pd.DataFrame(data=best_gatherings)
    df.to_csv("experiment results.csv")

# run_simulation()
run_simulation()