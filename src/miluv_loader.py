"""MILUV adapter scaffold for future validation (not executed in submitted paper)."""
CANONICAL_UWB=['timestamp','anchor_id','range_m','reliability','rssi','cir_ref']
CANONICAL_POSE=['timestamp','px','py','pz','qw','qx','qy','qz']
CANONICAL_IMU=['timestamp','ax','ay','az','gx','gy','gz']
def canonical_schema(): return {'uwb':CANONICAL_UWB,'pose':CANONICAL_POSE,'imu':CANONICAL_IMU}
