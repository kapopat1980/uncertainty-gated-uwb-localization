"""MARViN text loader for future mobile-AR validation (not executed in submitted paper)."""
import pandas as pd
POSE_COLS=['image_name','x','y','z','qw','qx','qy','qz']
def load_pose_file(path, unity_to_colmap=False):
    df=pd.read_csv(path,sep=r'\s+',names=POSE_COLS,comment='#')
    if unity_to_colmap: df['y']=-df['y']; df['qy']=-df['qy']
    return df
def load_accelerometer(path): return pd.read_csv(path,sep=r'\s+',names=['image_name','ax','ay','az'],comment='#')
def load_gyroscope_orientation(path): return pd.read_csv(path,sep=r'\s+',names=['image_name','qw','qx','qy','qz'],comment='#')
def load_magnetometer(path): return pd.read_csv(path,sep=r'\s+',names=['image_name','true_heading_deg'],comment='#')
