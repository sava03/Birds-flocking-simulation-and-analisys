from typing import Union
from pygame import Vector2
from enum import Enum, auto
import pygame as pg
from pygame.math import Vector2
from vi import Agent, Simulation
from vi.config import Config, dataclass, deserialize
import numpy as np
from numpy import ndarray

def adjust_speed(vector: Vector2, top_speed: Union[int, float]) -> Vector2:
    """adjusts vector by shrinking it if it exceeds the speed limit

    Args:
        vector (Vector2): vector in question
        top_speed (Union[int, float]): top speed in question

    Returns:
        Vector2: same or adjusted vector
    """    
    if vector.length() > top_speed:
        vector = vector.normalize()
        vector *= top_speed
        return vector
    return vector

def add_noise(vector: Vector2, mean: float = 0.0, std_dev: float = 0.2) -> Vector2:
    """adds gaussian noise to a vector

    Args:
        vector (Vector2): vector that is supposed to get some noise
        mean (float, optional): functions as mean for gaussian distribution we sample from. Defaults to 0.0.
        std_dev (float, optional): functions as standard deviation from gaussian distribution we sample from. Defaults to 0.2.

    Returns:
        Vector2: vector with added gaussian noise.
    """    
    noise: ndarray = np.random.normal(loc=mean, scale=std_dev, size=2)
    vector += Vector2(noise[0], noise[1])
    return vector

def get_neighbor_agent_ratio(n_neighbors: int, n_agents: int) -> float:
    """function that returns a the ratio between neighbors and agents. 
    The domain is [0,1].

    Args:
        n_neighbors (int): natural number of neighbors in the observable area of agent.
        n_agents (int): natural number of agents in the simulation.

    Returns:
        float: ratio between neighbors and agents.
    """    
    if n_agents == 0:
        return 0
    else:
        return n_neighbors/n_agents
    
def perform_basic_move(movement_vector: Vector2, top_speed: Union[int, float], mean: float = 0, std_dev: float = 0.2) -> Vector2:
    """basically chains the functionality from add_noise() and adjust_speed() together.

    Args:
        vector (Vector2): vector that is supposed to get some noise
        mean (float, optional): functions as mean for gaussian distribution we sample from. Defaults to 0.0.
        std_dev (float, optional): functions as standard deviation from gaussian distribution we sample from. Defaults to 0.2.
        vector (Vector2): vector in question
        top_speed (Union[int, float]): top speed in question

    Returns:
        Vector2: new movement_vector
    """    
    
    movement_vector = add_noise(movement_vector, mean, std_dev)
    movement_vector = adjust_speed(movement_vector, top_speed)
    return movement_vector


# ||||||||||||||||||||||||||||||||||||||||||


def make_decision(old_ratio: float, new_ratio: float, scaling_factor: float, threshold: float) -> bool:
    """function that determines the logic behind the decision process of whether an agent should stay
        in a particular site or not.

    Args:
        old_ratio (float): float value between 0 and 1 displaying the old ratio between observed neighbors and amount of agents
        new_ratio (float): float value between 0 and 1 displaying the new ratio between observed neighbors and amount of agents
        scaling_factor (float): scaling factor that scales difference between old and new ratio
        threshold (float): threshold value, where passing it or not decides whether the agent stays or leaves respectively

    Returns:
        bool: boolean value on whether agent will stay
    """    
    
    diff_ratio = new_ratio - old_ratio
    return new_ratio + diff_ratio * scaling_factor >= threshold


# ||||||||||||||||||||||||||||||||||||||||||


def get_ratio(agent: Agent, n_agents: int) -> float:
    n_neighbors: int = 0
    for _ in agent.in_proximity_accuracy():
        n_neighbors+=1
    
    if n_agents == 0:
        return 0
    else:
        return n_neighbors/n_agents
    
