# Yamcs Specifics

Besides the ROS2 interface, OmniLRS also integrates with [Yamcs](https://github.com/OmniLRS/OmniLRS/wiki/modes#yamcs-mission-control-system), an open-source ground-segment mission control system used for telemetry processing, telecommand handling, data archiving, and real-time mission operations. 

While ROS2 enables interaction with the robot and alteration of simulation states, integrating Yamcs allows for realistic implementation of TM/TC (Telemetry/Telecommand) flow. This leads to more authentic operator training and mission rehearsal scenarios. Furthermore, by incorporating Yamcs into the OmniLRS simulation environment, the tested operational setups can be more easily transferred to actual missions. 

> [!NOTE]
> The simulation can be executed either in Yamcs mode or ROS2 mode. The two modes are mutually exclusive and cannot be used simultaneously.

## YamcsTMTC

Yamcs framework is implemented through `YamcsTMTC` abstract class. 
The class is not intended for standalone use. Instead, it should be inherited by mission-specific rover controller classes, which extend the provided functionality to implement rover-specific behaviors. Therefore allowing control over a robot instance, by receiving TC and sending TM to Yamcs server. 

The class provides handlers that enable working with general concepts of Yamcs framework, that could be utilized by any rover:
* `IntervalsHandler` - Allows for easy handling of intervals, thus enables scheduling (non-)repeating tasks in intervals.
* `ObcHandler` - Facilitates work with rover's OBC, such as updating the rover's state from a central point.
* `DriveHandler` - Handles rover drive mechanics by translating high-level movement commands (e.g., speed and distance) into low-level wheel control operations
* `CommandsHandler` - Handles registration and execution of commands received from Yamcs by mapping predefined commands to controller-specific callback functions (functions are implemented inside a specific rover controllers that will utilize the CommandsHandler) 
* `ImagesHandler` - Facilitates interaction with Yamcs bucket storage for persisting images generated within the simulator

Provides two abstract functions that should be implemented by controller classes:
* `command_handlers()` - Gives the commands of the controller: the key of each command in the `.yaml` configuration file, with its handler and the names of its arguments. `setup_command_callbacks(commands_conf)` uses `CommandsHandler` to register them.
* `start_transmitting_data()` - Utilizes `IntervalsHandler` to setup and trigger update of rover's parameters in Yamcs 

## Mission-specific Implementation

Take a look at the implementation of `PragyaanController` for reference implementation of a specific controller that implements Yamcs interface through inheritance of `YamcsTMTC`.

Mission-specific controller classes should utilize the handlers provided by `YamcsTMTC`. All the additional behaviours specific to rover's use case should be implemented in the controller, or inside new custom classes.  

The diagram below visually presents the implementation of high-level Yamcs framework, as well as the relationship between the Pragyaan mission-specific example. The architecture follows a layered design, where `YamcsTMTC` provides reusable abstractions, while mission-specific controller extends the framework with rover-specific logic.

<img width="990" height="588" alt="OmniLRS-YamcsTMTC" src="https://github.com/user-attachments/assets/91e3783f-3f4e-4c26-b21b-c4472edf15d0" />



