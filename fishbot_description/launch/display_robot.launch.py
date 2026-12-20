import launch
import launch_ros
# 导入 ament 索引工具，用于在 ROS 2 环境中查找已安装功能包的绝对路径
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # 获取默认的urdf路径
    # 通过功能包名称 'fishbot_description' 查找其安装后的共享目录路径
    urdf_package_path = get_package_share_directory('fishbot_description')
    
    # 拼接默认的 URDF 模型文件完整路径
    default_urdf_path = os.path.join(urdf_package_path,'urdf','first_robot.urdf')
    
    # 拼接默认的 RViz 可视化配置文件完整路径
    defalut_rviz_config_path = os.path.join(urdf_package_path,'config','display_robot_model.rviz')
    
    # 声明一个urdf目录的参数，方便修改
    # 定义一个名为 'model' 的启动参数，默认值为上面拼接的 URDF 路径
    # 这样在命令行启动时，可以通过 model:=xxx 动态覆盖默认路径
    action_delare_arg_mode_path = launch.actions.DeclareLaunchArgument(
        name='model',default_value=str(default_urdf_path),description='加载的模型文件路径'
    )
    
    # 通过文件路径，获取内容，并转换成参数对象,以供传入 robot_state_publisher
    # 使用 Command 替换机制，在启动时动态执行 shell 命令 'cat <模型路径>' 来读取 URDF 文件内容
    substitutions_command_result = launch.substitutions.Command(['xacro ',launch.substitutions.LaunchConfiguration('model')])

    # 将读取到的 URDF 字符串内容封装为 ParameterValue 对象，并指定类型为字符串
    # 这是 ROS 2 Humble 及以后版本推荐的传参方式，确保节点能正确解析 URDF 内容
    robot_description_value = launch_ros.parameter_descriptions.ParameterValue(substitutions_command_result,value_type=str)

    # 启动 robot_state_publisher 节点
    # 该节点读取 robot_description 参数，根据 URDF 模型和关节状态，实时计算并发布机器人的 TF 坐标变换
    action_robot_state_publisher = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description':robot_description_value}]
    )

    # 启动 joint_state_publisher 节点
    # 该节点负责发布机器人的关节状态（Joint States），如果模型没有物理控制器，它会提供默认的零值或 GUI 交互
    action_joint_state_publisher = launch_ros.actions.Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
    )

    # 启动 RViz2 3D 可视化节点
    # 通过 -d 参数指定默认的 RViz 配置文件，启动时自动加载预设的显示布局（如 RobotModel、TF 等）
    action_rviz_node = launch_ros.actions.Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', defalut_rviz_config_path]
    )

    # 返回启动描述对象
    # 将上述声明的参数和需要启动的节点按顺序放入 LaunchDescription 列表中，供 ROS 2 启动系统解析和执行
    return launch.LaunchDescription(
        [action_delare_arg_mode_path,
         action_robot_state_publisher,
         action_joint_state_publisher,
         action_rviz_node
         
        ]
    )