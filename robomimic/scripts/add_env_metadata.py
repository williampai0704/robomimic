"""
Helper script to add env_args metadata to hdf5 files collected with robosuite
that are missing the metadata required by robomimic scripts.

This script converts env_info (from robosuite data collection) to env_args
(required by robomimic).

Args:
    dataset (str): path to input hdf5 dataset
    env_name (str): name of the environment (e.g., "Lift", "MugLift", "PickPlaceCan")
    robot (str): robot name (default: "Panda")
    
Example usage:
    python add_env_metadata.py --dataset /path/to/demo.hdf5 --env_name MugLift
    python add_env_metadata.py --dataset /path/to/demo.hdf5 --env_name Lift --robot Panda
"""

import h5py
import json
import argparse
import os


def add_env_metadata(dataset_path, env_name, robot="Panda"):
    """
    Add env_args metadata to an hdf5 file.
    
    Args:
        dataset_path (str): path to hdf5 file
        env_name (str): name of the robosuite environment
        robot (str): robot name (default: Panda)
    """
    # Check if file exists
    if not os.path.exists(dataset_path):
        raise ValueError(f"Dataset file does not exist: {dataset_path}")
    
    # Open the file in read-write mode
    f = h5py.File(dataset_path, "r+")
    
    # Check if env_args already exists
    if "env_args" in f["data"].attrs:
        print(f"Warning: 'env_args' already exists in {dataset_path}")
        response = input("Do you want to overwrite it? (y/n): ")
        if response.lower() != 'y':
            print("Aborting.")
            f.close()
            return
    
    # Try to extract information from existing env_info if available
    env_kwargs = {}
    if "env_info" in f["data"].attrs:
        try:
            env_info = json.loads(f["data"].attrs["env_info"])
            print(f"Found existing env_info: {env_info}")
            
            # Extract relevant information
            if "robots" in env_info:
                robot = env_info["robots"]
            if "controller_configs" in env_info:
                env_kwargs["controller_configs"] = env_info["controller_configs"]
            
            # Update env_name in env_info if it's different from input
            if "env_name" in env_info and env_info["env_name"] != env_name:
                print(f"Updating env_name in env_info from '{env_info['env_name']}' to '{env_name}'")
                env_info["env_name"] = env_name
                f["data"].attrs["env_info"] = json.dumps(env_info)
        except Exception as e:
            print(f"Warning: Could not parse env_info: {e}")
    
    # Construct env_args in the format robomimic expects
    env_args = {
        "env_name": env_name,
        "type": 1,  # EnvType.ROBOSUITE_TYPE = 1
        "env_kwargs": {
            "robots": robot,
            "has_renderer": False,
            "has_offscreen_renderer": True,
            "ignore_done": True,
            "use_camera_obs": True,
            "control_freq": 20,
            "reward_shaping": False,
        }
    }
    
    # Add controller configs if we found them
    if "controller_configs" in env_kwargs:
        env_args["env_kwargs"]["controller_configs"] = env_kwargs["controller_configs"]
    
    # Write the env_args attribute
    env_args_str = json.dumps(env_args, indent=4)
    f["data"].attrs["env_args"] = env_args_str
    
    print("\n" + "="*60)
    print("Successfully added env_args metadata:")
    print("="*60)
    print(env_args_str)
    print("="*60)
    
    f.close()
    print(f"\nUpdated file: {dataset_path}")
    print("You can now use this file with robomimic scripts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Add env_args metadata to hdf5 files for robomimic compatibility"
    )
    parser.add_argument(
        "--dataset",
        type=str,
        required=True,
        help="path to input hdf5 dataset",
    )
    parser.add_argument(
        "--env_name",
        type=str,
        required=True,
        help="name of the robosuite environment (e.g., Lift, MugLift, PickPlaceCan)",
    )
    parser.add_argument(
        "--robot",
        type=str,
        default="Panda",
        help="robot name (default: Panda)",
    )
    
    args = parser.parse_args()
    add_env_metadata(args.dataset, args.env_name, args.robot)

