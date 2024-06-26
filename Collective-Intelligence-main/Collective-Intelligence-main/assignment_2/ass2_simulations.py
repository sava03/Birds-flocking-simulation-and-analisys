from sys import path
import os
from fox import Fox, Fox_EA
from rabbit import Rabbit_R1, Rabbit_R1_EA
from grass import Grass
from agent_v2 import Agent_V2
from typing import cast
import matplotlib.pyplot as plt
import signal
import threading
import time

path.append(os.path.abspath("GitHub/Collective-Intelligence/"))
path.append(os.path.abspath("GitHub/Collective-Intelligence/assignment_0"))

# print(path)
from vi import Simulation, Config, HeadlessSimulation

class Custom_Config(Config):
    n_grass: int = 10




class Custom_Sim(Simulation):



    def after_update(self):

        super().after_update()
        self.config = cast(Custom_Config, self.config)
        n_grass: int = 0
        for entity in self._agents:
            entity = cast(Agent_V2, entity)
            if entity.of_type() == "grass":
                n_grass += 1
            
        if n_grass < self.config.n_grass:
            self.batch_spawn_agents(self.config.n_grass-n_grass ,Grass, ["C:/Users/Sava/Downloads/Collective-Intelligence-main/Collective-Intelligence-main/images/green.png"])


    

def run_simulation(seed = 0, duration = 5000, movement_speed = 3, radius = 150, n_rabbits = 15, n_fox = 10, n_grass = 10) -> float:

    sim = Custom_Sim(config=Custom_Config(seed=seed,
                                        duration=duration,
                                        image_rotation=True,
                                        movement_speed=movement_speed,
                                        radius=radius))
    sim.batch_spawn_agents(n_rabbits, Rabbit_R1_EA, ["C:/Users/Sava/Downloads/Collective-Intelligence-main/Collective-Intelligence-main/images/red.png"])
    sim.batch_spawn_agents(n_grass, Grass, ["C:/Users/Sava/Downloads/Collective-Intelligence-main/Collective-Intelligence-main/images/green.png"])
    sim.batch_spawn_agents(n_fox, Fox_EA, ["C:/Users/Sava/Downloads/Collective-Intelligence-main/Collective-Intelligence-main/images/bird.png"])
    sim.run()



def run_experiment(n_trials: int = 1, n_grass_list = [10], movement_speed= 3, radius: int = 150, duration: int = 500, file_name: str = None, n_rabbits = 15, n_fox = 10) -> None:
    for attempt in range(1, n_trials + 1):
        for n_grass in n_grass_list:
            Agent_V2.all_rabbits = 0
            Agent_V2.dead_rabbits = 0
            Agent_V2.reproduced_rabbits = 0

            Agent_V2.all_fox = 0
            Agent_V2.dead_fox = 0
            Agent_V2.reproduced_fox = 0

            ratio = run_simulation(duration=duration, movement_speed=movement_speed, radius=radius, n_grass = n_grass, n_rabbits=n_rabbits, n_fox=n_fox)

            Agent_V2.all_rabbits = (n_rabbits + Agent_V2.reproduced_rabbits) - Agent_V2.dead_rabbits
            print("Reproduced rabbits: ", Agent_V2.reproduced_rabbits)
            print("Dead Rabbits: ", Agent_V2.dead_rabbits)
            print("All Rabbits: ",Agent_V2.all_rabbits)
            print("...")

            Agent_V2.all_fox = (n_fox + Agent_V2.reproduced_fox) - Agent_V2.dead_fox
            print("Reproduced Foxes: ", Agent_V2.reproduced_fox)
            print("Dead Foxes: ", Agent_V2.dead_fox)
            print("All Foxes: ", Agent_V2.all_fox)

            print("---------------------------------------")

            print(Rabbit_R1.all_rabbits_list)

            rabbit_frames = []
            for i in range(len(Rabbit_R1.all_rabbits_list)):
                rabbit_frames.append(i)


            fox_frames = []
            for i in range(len(Fox.all_fox_list)):
                fox_frames.append(i)


            x_rabbit = rabbit_frames
            y_rabbit = Rabbit_R1.all_rabbits_list




            x_fox = fox_frames
            y_fox = Fox.all_fox_list




            plt.plot(x_rabbit, y_rabbit, linestyle='-', color='b')
            plt.plot(x_fox, y_fox, linestyle='-', color='r')
            plt.title('Plot of rabbits population')
            plt.xlabel('Frames')
            plt.ylabel('Rabbits')
            #plt.legend(loc = "best")
            plt.grid(True)
            plt.show()


run_experiment()



