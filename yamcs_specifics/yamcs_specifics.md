# Yamcs Specifics

[Placeholder TODO @Aleksa]

Besides the ROS2 interface, OmniLRS also integrates with [Yamcs](https://yamcs.org/), an open-source ground-segment mission control system used for telemetry processing, telecommand handling, data archiving, and real-time mission operations. While ROS2 enables interaction with the robot and alteration of simulation states, integrating Yamcs allows for realistic implementation of TM/TC (Telemetry/Telecommand) flow. This allows for more authentic operator training and mission rehearsal scenarios. Furthermore, by incorporating Yamcs into the OmniLRS simulation environment, the tested operational setups can be more easily transferred to actual missions. 
