#!/usr/bin/env python3
"""
ADAS KPI Analysis - Streamlit Web UI (KPI selection + compute + preview + save)
with CSV metadata row copy into output Excel (CSV columns first)
Save as: adas_kpi_tool_streamlit_kpi_v3_with_csv.py
Run: streamlit run adas_kpi_tool_streamlit_kpi_v3_with_csv.py
"""
import os
import io
import base64
import tempfile
import warnings
import numpy as np
import pandas as pd
import urllib.parse
from asammdf import MDF
from scipy import signal
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from adas_kpi_mappings import FEATURES, FEATURE_KPI_DEFS, FEATURE_SIGNAL_MAP, get_kpi_display_list

warnings.simplefilter(action='ignore', category=pd.errors.PerformanceWarning)

# Configuration

CHANNELS = {
    'Time': 't',
    'SV_Speed_GPS': 'Msg3\\Speed',
    'SV_Speed_IPC': 'Speed_IPC',
    'SV_Set_Speed': 'ACC_Set_Speed',
    'SV_Accel_X': 'BMC_Acceleration\\Acceleration_X',
    'SV_Accel_Y': 'BMC_Acceleration\\Acceleration_Y',
    'Lane_Curvature': 'Lane_Curvature',
    'Obstacle_Dist_X': 'ObstaclePosX',
    'Obstacle_Dist_Y': 'ObstaclePosY',
    'Obstacle_Vel_X': 'ObstacleVelX',
    'Obstacle_Accel_X': 'Object_Accel_X',
    'Lane_Offset': 'Lane_Offset',
    'Yaw_Rate': 'Yaw_Rate',
    'Steering_Angle': 'Steering_Angle',
    'Lane_Width': 'Lane_Width',
    'Lane_Marking_Left': 'Lane_Marking_Left',
    'Lane_Marking_Right': 'Lane_Marking_Right'
}

MASTER_EXCEL_NAME = "Master_ADAS_Report.xlsx"

EXCEL_COLUMNS = [
    "Sr. No.", "File Number", "Test Case No.", "Tag", "Description",
    "Feature", "Obstacle ID", "Mobileye Ver",
    "TPOI1", "TPOI2", "Duration [s]",
    "SV Speed Range POI1", "SV Speed Range POI2",
    "TV Speed Range POI1", "TV Speed Range POI2",
    "POI1 SV Speed GPS [kmph]", "POI1 Set Speed [kmph]",
    "POI1 TV Speed [kmph]", "POI1 Rel. Speed [kmph]",
    "POI1 Headway [m]", "POI1 Timegap [s]", "POI1 TTC [s]",
    "POI1 Long. Acc [m/s2]", "POI1 Long. Jerk [m/s3]",
    "POI1 Lane Offset [m]", "POI1 Lat. Acc [m/s2]", "POI1 Lat. Jerk [m/s3]",
    "POI2 SV Speed GPS [kmph]", "POI2 Set Speed [kmph]",
    "POI2 TV Speed [kmph]", "POI2 Rel. Speed [kmph]",
    "POI2 Headway [m]", "POI2 Timegap [s]", "POI2 TTC [s]",
    "POI2 Long. Acc [m/s2]", "POI2 Long. Jerk [m/s3]",
    "POI2 Lane Offset [m]", "POI2 Lat. Acc [m/s2]", "POI2 Lat. Jerk [m/s3]",
    "Avg. SV Speed [kmph]", "Max. SV Speed [kmph]", "Min. SV Speed [kmph]", "Max. Delta SV Speed [kmph]",
    "Avg. TV Speed [kmph]", "Max. TV Speed [kmph]", "Min. TV Speed [kmph]",
    "Avg. Rel. Speed [kmph]", "Max. Rel. Speed [kmph]", "Min. Rel. Speed [kmph]",
    "Avg. Headway [m]", "Max. Headway [m]", "Min. Headway [m]",
    "Avg. Lat. Dist [m]", "Max. Lat. Dist [m]", "Min. Lat. Dist [m]", "Max. Delta Lat. Dist [m]",
    "Avg. Lane Offset [m]", "Max. Lane Offset [m]", "Min. Lane Offset [m]", "Max. Delta Lane Offset [m]",
    "Avg. Timegap [s]", "Max. Timegap [s]", "Min. Timegap [s]", "Max. Delta Timegap [s]", "Timegap SD",
    "Avg. TTC [s]", "Max. TTC [s]", "Min. TTC [s]", "Max. Delta TTC [s]",
    "Avg. Long. Acc [m/s2]", "Max. Long. Acc [m/s2]", "Min. Long. Acc [m/s2]",
    "Avg. TV Acc [m/s2]", "Max. TV Acc [m/s2]", "Min. TV Acc [m/s2]",
    "Avg. Lat. Acc [m/s2]", "Max. Lat. Acc [m/s2]", "Min. Lat. Acc [m/s2]",
    "RMS Long. Jerk [m/s3]", "MAV Long. Jerk [m/s3]", "Max. Long. Jerk [m/s3]", "Min. Long. Jerk [m/s3]",
    "RMS Lat. Jerk [m/s3]", "MAV Lat. Jerk [m/s3]", "Max. Lat. Jerk [m/s3]", "Min. Lat. Jerk [m/s3]",
    "Avg. Steering Angle [deg]", "Max. Steering Angle [deg]", "Min. Steering Angle [deg]",
    "Avg. Yaw Rate [deg/s]", "Max. Yaw Rate [deg/s]", "Min. Yaw Rate [deg/s]"
]

# ---------------------------
# Helper functions
# ---------------------------
def butter_lowpass_filter(data, cutoff, fs, order=4):
    try:
        arr = np.asarray(data, dtype=float)
    except Exception:
        return data
    if arr.size < 6:
        return arr
    if cutoff <= 0 or fs <= 0:
        return arr
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    if normal_cutoff >= 0.99:
        return arr
    order = max(1, min(int(order), 8))
    try:
        b, a = signal.butter(order, normal_cutoff, btype='low', analog=False)
        filtered = signal.filtfilt(order=order, b=b, a=a, x=arr)
    except TypeError:
        # compatibility if scipy signature differs
        b, a = signal.butter(order, normal_cutoff, btype='low', analog=False)
        filtered = signal.filtfilt(b, a, arr, padlen=3*(max(len(a), len(b))))
    except Exception:
        return arr
    return filtered

def compute_jerk(acc, t, fs):
    acc = np.asarray(acc, dtype=float)
    n = acc.size
    if n == 0:
        return np.array([], dtype=float)
    if n == 1:
        return np.array([0.0], dtype=float)
    t = np.asarray(t, dtype=float)
    if t.size != n or np.any(np.diff(t) <= 0) or np.allclose(np.diff(t), 0):
        t = np.arange(n) / float(fs if fs > 0 else 100.0)
    jerk = np.empty(n, dtype=float)
    jerk[0] = (acc[1] - acc[0]) / (t[1] - t[0])
    jerk[-1] = (acc[-1] - acc[-2]) / (t[-1] - t[-2])
    if n > 2:
        jerk[1:-1] = (acc[2:] - acc[:-2]) / (t[2:] - t[:-2])
    else:
        jerk[1:-1] = 0.0
    jerk = np.nan_to_num(jerk, nan=0.0, posinf=0.0, neginf=0.0)
    return jerk

def get_closest_value(df, time_col, target_time, value_col):
    if value_col not in df.columns:
        return 0
    idx = (np.abs(df[time_col] - target_time)).argmin()
    val = df[value_col].iloc[idx]
    return val if not pd.isna(val) else 0

def get_stats(series):
    if series is None or getattr(series, 'empty', False):
        return {'avg': 0, 'max': 0, 'min': 0}
    return {'avg': series.mean(), 'max': series.max(), 'min': series.min()}

def find_col(df, keywords):
    if isinstance(keywords, str):
        keywords = [keywords]
    for key in keywords:
        for col in df.columns:
            try:
                if key.lower() in str(col).lower():
                    return col
            except Exception:
                continue
    return None

def get_speed_range_text(val):
    if pd.isna(val) or val == 0:
        return "0 - 10"
    lower = int(val / 10) * 10
    return f"{lower} - {lower + 10}"

def scan_obstacles(df, timestamp, max_ids=16, lane_threshold=1.8):
    active_objects = []
    try:
        idx = (np.abs(df['Time'] - timestamp)).argmin()
    except Exception:
        return []
    for i in range(max_ids):
        col_x = find_col(df, [f"ObstaclePosX{i}", f"ObstaclePosX_{i}"])
        col_y = find_col(df, [f"ObstaclePosY{i}", f"ObstaclePosY_{i}"])
        if not col_x or not col_y:
            continue
        try:
            dx = df[col_x].iloc[idx]
            dy = df[col_y].iloc[idx]
        except Exception:
            continue
        if pd.isna(dx) or pd.isna(dy):
            continue
        try:
            dx = float(dx)
            dy = float(dy)
        except Exception:
            continue
        if 0.1 < dx < 250:
            active_objects.append({'id': str(i), 'x': dx, 'y': dy})
    return active_objects

# ---------------------------
# Preprocess signals
# ---------------------------
def preprocess_signals(df, fs, obs_num, feature):
    col_sv_spd = find_col(df, [CHANNELS['SV_Speed_GPS'], 'Msg3\\Speed', 'Speed'])
    col_sv_set = find_col(df, [CHANNELS['SV_Set_Speed'], 'Set_Speed', 'ACC_Set'])
    col_acc_x = find_col(df, [CHANNELS['SV_Accel_X'], 'Acceleration_X', 'Accel_X'])
    col_acc_y = find_col(df, [CHANNELS['SV_Accel_Y'], 'Acceleration_Y', 'Accel_Y'])
    col_curv = find_col(df, ['Lane_Curvature', 'Curvature'])
    col_lane_off = find_col(df, ['Lane_Offset', 'LaneOffset'])
    col_yaw = find_col(df, ['Yaw_Rate', 'YawRate'])
    col_steer = find_col(df, ['Steering_Angle', 'SteeringAngle', 'Steer'])
    col_lane_width = find_col(df, ['Lane_Width', 'LaneWidth'])
    col_lane_left = find_col(df, ['Lane_Marking_Left', 'LaneLeft'])
    col_lane_right = find_col(df, ['Lane_Marking_Right', 'LaneRight'])
    col_tgt_dist_x = find_col(df, [f"ObstaclePosX{obs_num}", f"ObstaclePosX_{obs_num}"])
    col_tgt_dist_y = find_col(df, [f"ObstaclePosY{obs_num}", f"ObstaclePosY_{obs_num}"])
    col_tgt_vel_x = find_col(df, [f"ObstacleVelX{obs_num}", f"ObstacleVelX_{obs_num}"])
    col_tgt_acc_x = find_col(df, [f"Object_Accel_X{obs_num}", "Object_Accel_X"])

    col_map = {
        'SV_Speed': col_sv_spd,
        'Set_Speed': col_sv_set,
        'Acc_X': col_acc_x,
        'Acc_Y': col_acc_y,
        'Curvature': col_curv,
        'Lane_Offset': col_lane_off,
        'Yaw_Rate': col_yaw,
        'Steering_Angle': col_steer,
        'Lane_Width': col_lane_width,
        'Lane_Left': col_lane_left,
        'Lane_Right': col_lane_right,
        'Tgt_Dist_X': col_tgt_dist_x,
        'Tgt_Dist_Y': col_tgt_dist_y,
        'Tgt_Vel_X': col_tgt_vel_x,
        'Tgt_Acc_X': col_tgt_acc_x
    }

    df['Time'] = pd.to_numeric(df['Time'], errors='coerce')
    df['Time'] = df['Time'].interpolate(limit_direction='both').ffill().bfill()
    t = df['Time'].to_numpy(dtype=float)

    def get_numeric(col_name, fill=0.0):
        if not col_name or col_name not in df.columns:
            return np.full(len(df), fill, dtype=float)
        s = pd.to_numeric(df[col_name], errors='coerce')
        s = s.interpolate(limit_direction='both').ffill().bfill().fillna(fill)
        return s.to_numpy(dtype=float)

    acc_x = get_numeric(col_acc_x, fill=0.0)
    filt_acc_x = butter_lowpass_filter(acc_x, cutoff=10.0, fs=fs, order=4)
    filt_acc_x = np.asarray(filt_acc_x, dtype=float)
    if filt_acc_x.size != len(df):
        filt_acc_x = np.resize(filt_acc_x, len(df))
    df['SV_Accel_X_raw'] = acc_x
    df['Filt_Acc_X'] = filt_acc_x
    df['Jerk_X'] = compute_jerk(filt_acc_x, t, fs)

    acc_y = get_numeric(col_acc_y, fill=0.0)
    filt_acc_y = butter_lowpass_filter(acc_y, cutoff=8.0, fs=fs, order=4)
    filt_acc_y = np.asarray(filt_acc_y, dtype=float)
    if filt_acc_y.size != len(df):
        filt_acc_y = np.resize(filt_acc_y, len(df))
    df['SV_Accel_Y_raw'] = acc_y
    df['Filt_Acc_Y'] = filt_acc_y
    df['Jerk_Y'] = compute_jerk(filt_acc_y, t, fs)

    tgt_acc = get_numeric(col_tgt_acc_x, fill=0.0)
    tgt_filt = butter_lowpass_filter(tgt_acc, cutoff=10.0, fs=fs, order=4)
    tgt_filt = np.asarray(tgt_filt, dtype=float)
    if tgt_filt.size != len(df):
        tgt_filt = np.resize(tgt_filt, len(df))
    df['Tgt_Filt_Acc'] = tgt_filt

    rel_spd = get_numeric(col_tgt_vel_x, fill=0.0)
    df['Rel_Speed'] = rel_spd
    if col_sv_spd and col_sv_spd in df.columns:
        sv_spd = get_numeric(col_sv_spd, fill=0.0)
        df[col_sv_spd] = sv_spd
        df['TV_Speed'] = sv_spd + rel_spd
    else:
        df['TV_Speed'] = rel_spd

    if col_tgt_dist_x and col_tgt_dist_x in df.columns and col_sv_spd and col_sv_spd in df.columns:
        headway = get_numeric(col_tgt_dist_x, fill=0.0)
        v_ms = df[col_sv_spd].to_numpy(dtype=float) / 3.6
        v_ms = np.where(v_ms == 0, 0.1, v_ms)
        df['Timegap'] = headway / v_ms
        rel_ms = np.where(df['Rel_Speed'].to_numpy(dtype=float) == 0,
                          0.1,
                          np.abs(df['Rel_Speed'].to_numpy(dtype=float) / 3.6))
        df['TTC'] = headway / rel_ms
    else:
        df['Timegap'] = np.full(len(df), 0.0)
        df['TTC'] = np.full(len(df), 0.0)

    signal_map = {
        'SV_Speed_GPS': col_sv_spd,
        'Set_Speed': col_sv_set,
        'TV_Speed': 'TV_Speed',
        'Headway': col_tgt_dist_x,
        'Lateral_Dist': col_tgt_dist_y,
        'Rel_Speed': 'Rel_Speed',
        'Timegap': 'Timegap',
        'TTC': 'TTC',
        'SV_Accel_X': 'Filt_Acc_X',
        'SV_Accel_Y': 'Filt_Acc_Y',
        'Tgt_Accel': 'Tgt_Filt_Acc',
        'Jerk_X': 'Jerk_X',
        'Jerk_Y': 'Jerk_Y',
        'Lane_Curvature': col_curv,
        'Lane_Offset': col_lane_off,
        'Yaw_Rate': col_yaw,
        'Steering_Angle': col_steer,
        'Lane_Width': col_lane_width,
        'Lane_Marking_Left': col_lane_left,
        'Lane_Marking_Right': col_lane_right
    }

    for c in ['Filt_Acc_X', 'Jerk_X', 'Filt_Acc_Y', 'Jerk_Y',
              'Tgt_Filt_Acc', 'TV_Speed', 'Rel_Speed', 'Timegap', 'TTC']:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0.0).astype(float)

    return df, signal_map, col_map

# ---------------------------
# KPI helper
# ---------------------------
def select_columns_for_kpi(kpi_desc):
    kpi_desc = kpi_desc.lower()
    cols = set()
    header_cols = [
        "File Number", "Test Case No.", "Tag", "Description", "Feature",
        "Obstacle ID", "Mobileye Ver", "TPOI1", "TPOI2", "Duration [s]"
    ]
    cols.update(header_cols)

    if "headway" in kpi_desc or "time gap" in kpi_desc or "timegap" in kpi_desc:
        cols.update([
            "POI1 Headway [m]", "POI2 Headway [m]",
            "Avg. Headway [m]", "Max. Headway [m]", "Min. Headway [m]"
        ])
    if "speed" in kpi_desc or "set speed" in kpi_desc or "overshoot" in kpi_desc:
        cols.update([
            "POI1 SV Speed GPS [kmph]", "POI2 SV Speed GPS [kmph]",
            "Avg. SV Speed [kmph]", "Max. SV Speed [kmph]", "Min. SV Speed [kmph]"
        ])
    if "tv speed" in kpi_desc or "tgt" in kpi_desc:
        cols.update([
            "POI1 TV Speed [kmph]", "POI2 TV Speed [kmph]", "Avg. TV Speed [kmph]"
        ])
    if "accel" in kpi_desc or "acceleration" in kpi_desc or "decel" in kpi_desc:
        cols.update([
            "POI1 Long. Acc [m/s2]", "POI2 Long. Acc [m/s2]",
            "Avg. Long. Acc [m/s2]", "Max. Long. Acc [m/s2]", "Min. Long. Acc [m/s2]"
        ])
    if "jerk" in kpi_desc:
        cols.update([
            "POI1 Long. Jerk [m/s3]", "POI2 Long. Jerk [m/s3]",
            "RMS Long. Jerk [m/s3]", "MAV Long. Jerk [m/s3]",
            "Max. Long. Jerk [m/s3]", "Min. Long. Jerk [m/s3]"
        ])
    if "lat" in kpi_desc or "lateral" in kpi_desc:
        cols.update([
            "POI1 Lat. Acc [m/s2]", "POI2 Lat. Acc [m/s2]",
            "Avg. Lat. Acc [m/s2]",
            "POI1 Lat. Jerk [m/s3]", "POI2 Lat. Jerk [m/s3]", "RMS Lat. Jerk [m/s3]"
        ])
    if "ttc" in kpi_desc:
        cols.update([
            "POI1 TTC [s]", "POI2 TTC [s]",
            "Avg. TTC [s]", "Max. TTC [s]", "Min. TTC [s]"
        ])
    if "time lag" in kpi_desc or "lag" in kpi_desc:
        cols.update([
            "POI1 Timegap [s]", "POI2 Timegap [s]",
            "Avg. Timegap [s]", "Timegap SD"
        ])

    if len(cols) == len(header_cols):
        cols.update([
            "POI1 SV Speed GPS [kmph]", "POI2 SV Speed GPS [kmph]",
            "Avg. SV Speed [kmph]"
        ])
    return [c for c in EXCEL_COLUMNS if c in cols]

def compute_kpi_values(feature, kpi_num, df_slice):
    out = {}
    if df_slice is None or df_slice.empty:
        return out

    sv_col = find_col(df_slice, [CHANNELS['SV_Speed_GPS'], 'Msg3\\Speed',
                                 'Speed', 'SV_Speed_GPS'])
    if sv_col and sv_col in df_slice.columns:
        spd = pd.to_numeric(df_slice[sv_col], errors='coerce').dropna()
    elif 'TV_Speed' in df_slice.columns:
        spd = pd.to_numeric(df_slice['TV_Speed'], errors='coerce').dropna()
    else:
        spd = pd.Series(dtype=float)

    out["Avg. SV Speed [kmph]"] = round(spd.mean(), 2) if not spd.empty else 0
    out["Max. SV Speed [kmph]"] = round(spd.max(), 2) if not spd.empty else 0
    out["Min. SV Speed [kmph]"] = round(spd.min(), 2) if not spd.empty else 0

    if 'TV_Speed' in df_slice.columns:
        tv = pd.to_numeric(df_slice['TV_Speed'], errors='coerce').dropna()
        out["Avg. TV Speed [kmph]"] = round(tv.mean(), 2) if not tv.empty else 0

    headway_col = find_col(df_slice, ['ObstaclePosX', 'Headway',
                                      'TGT_DIST', 'Obstacle_Dist_X'])
    if headway_col and headway_col in df_slice.columns:
        hd = pd.to_numeric(df_slice[headway_col], errors='coerce').dropna()
        out["Avg. Headway [m]"] = round(hd.mean(), 2) if not hd.empty else 0
        out["Max. Headway [m]"] = round(hd.max(), 2) if not hd.empty else 0
        out["Min. Headway [m]"] = round(hd.min(), 2) if not hd.empty else 0

    if 'Filt_Acc_X' in df_slice.columns:
        accx = pd.to_numeric(df_slice['Filt_Acc_X'], errors='coerce').dropna()
        out["Avg. Long. Acc [m/s2]"] = round(accx.mean(), 2) if not accx.empty else 0
        out["Max. Long. Acc [m/s2]"] = round(accx.max(), 2) if not accx.empty else 0
        out["Min. Long. Acc [m/s2]"] = round(accx.min(), 2) if not accx.empty else 0
    if 'Jerk_X' in df_slice.columns:
        jx = pd.to_numeric(df_slice['Jerk_X'], errors='coerce').dropna()
        out["RMS Long. Jerk [m/s3]"] = round(np.sqrt(np.mean(jx**2)), 2) if not jx.empty else 0
        out["MAV Long. Jerk [m/s3]"] = round(np.mean(np.abs(jx)), 2) if not jx.empty else 0
        out["Max. Long. Jerk [m/s3]"] = round(jx.max(), 2) if not jx.empty else 0
        out["Min. Long. Jerk [m/s3]"] = round(jx.min(), 2) if not jx.empty else 0

    if 'Filt_Acc_Y' in df_slice.columns:
        accy = pd.to_numeric(df_slice['Filt_Acc_Y'], errors='coerce').dropna()
        out["Avg. Lat. Acc [m/s2]"] = round(accy.mean(), 2) if not accy.empty else 0
    if 'Jerk_Y' in df_slice.columns:
        jy = pd.to_numeric(df_slice['Jerk_Y'], errors='coerce').dropna()
        out["RMS Lat. Jerk [m/s3]"] = round(np.sqrt(np.mean(jy**2)), 2) if not jy.empty else 0

    if 'Timegap' in df_slice.columns:
        tg = pd.to_numeric(df_slice['Timegap'], errors='coerce').dropna()
        out["Avg. Timegap [s]"] = round(tg.mean(), 3) if not tg.empty else 0
        out["Timegap SD"] = round(tg.std(), 3) if not tg.empty else 0
    if 'TTC' in df_slice.columns:
        ttc = pd.to_numeric(df_slice['TTC'], errors='coerce').dropna()
        out["Avg. TTC [s]"] = round(ttc.mean(), 3) if not ttc.empty else 0

    return out

# ---------------------------
# Streamlit UI
# ---------------------------
st.set_page_config(page_title="ADAS KPI Analysis", layout="wide")
st.title("Multi-feature ADAS KPI Analysis (KPI v3 + CSV metadata)")

# File upload (MF4)
uploaded_file = st.file_uploader("Upload MF4/MDF file", type=["mf4", "MF4", "mdf", "MDF"])
if uploaded_file is None:
    st.info("Please upload an MF4/MDF file to begin.")
    st.stop()

# Safety check: ensure uploaded_file is not None before accessing attributes
if uploaded_file is None or not hasattr(uploaded_file, 'name'):
    st.error("File upload error. Please try uploading the file again.")
    st.stop()

with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
    tmp.write(uploaded_file.read())
    tmp_path = tmp.name

st.success(f"Saved upload to temporary file: {os.path.basename(tmp_path)}")

# Original MF4 name (used for CSV match + File Number)
original_mf4_name = getattr(uploaded_file, "name", None)
if not original_mf4_name:
    original_mf4_name = os.path.basename(tmp_path)
original_mf4_name = str(original_mf4_name).strip()

# ---------------------------
# Optional: metadata CSV(s)
# ---------------------------
csv_files = st.file_uploader(
    "Upload metadata CSV(s) (contains 'BLF&MF4&Video Filename' column)",
    type=["csv"],
    accept_multiple_files=True
)

df_csv = None
csv_filename_col = None
matched_csv_row = None
csv_cols = []

if csv_files:
    csv_list = []
    for cf in csv_files:
        try:
            cf.seek(0)
            csv_list.append(pd.read_csv(cf))
        except Exception:
            cf.seek(0)
            csv_list.append(pd.read_csv(cf, encoding='latin1', engine='python'))
    df_csv = pd.concat(csv_list, ignore_index=True, sort=False)
    st.success(f"Loaded metadata CSV(s) — {len(df_csv)} rows combined")

    # CSV columns in original order (for the output Excel first block)
    csv_cols = list(df_csv.columns)

    # detect filename column
    if "BLF&MF4&Video Filename" in df_csv.columns:
        csv_filename_col = "BLF&MF4&Video Filename"
    else:
        candidates = [c for c in df_csv.columns
                      if all(p in c.lower() for p in ["blf", "mf4", "video"])]
        if candidates:
            csv_filename_col = candidates[0]
        else:
            if df_csv.shape[1] >= 2:
                csv_filename_col = df_csv.columns[-2]
            else:
                csv_filename_col = df_csv.columns[0]

    st.write(f"Using CSV filename column: **{csv_filename_col}**")

    def _normalize_name(s):
        if s is None:
            return ""
        s = str(s)
        s = s.strip().strip('"').strip("'")
        try:
            s = urllib.parse.unquote(s)
        except Exception:
            pass
        s = s.replace("_", " ").replace("-", " ").replace(".", " ").lower().strip()
        return s

    orig_full = _normalize_name(original_mf4_name)
    orig_noext = _normalize_name(os.path.splitext(original_mf4_name)[0])

    df_csv['_match_key'] = df_csv[csv_filename_col].apply(lambda x: _normalize_name(x))

    matches = df_csv[df_csv['_match_key'] == orig_full]
    if matches.empty:
        matches = df_csv[df_csv['_match_key'] == orig_noext]
    if matches.empty and orig_noext:
        matches = df_csv[df_csv['_match_key'].str.contains(orig_noext, na=False)]
    if matches.empty and orig_full:
        matches = df_csv[df_csv['_match_key'].str.contains(orig_full, na=False)]
    if matches.empty:
        token = orig_noext.split()[0] if orig_noext else ""
        if token:
            matches = df_csv[df_csv['_match_key'].str.contains(token, na=False)]

    if not matches.empty:
        matched_csv_row = matches.iloc[0].drop(labels=['_match_key'], errors='ignore')
        st.success(f"Found matching CSV row for uploaded file: {original_mf4_name}")
    else:
        matched_csv_row = None
        st.info("No matching row found in uploaded CSV(s) for this MF4 filename. CSV columns will be included but left blank.")
else:
    csv_cols = []

# ---------------------------
# Optional video: convert non-MP4 -> MP4 (ffmpeg) + player with draggable frame-accurate progress bar
# ---------------------------
st.write("### Optional: Upload/Play video (drag progress bar to seek to frames)")

video_file = st.file_uploader("Upload video file", type=["mp4","mov","avi","mkv","webm","ogg","ogv","flv"], accept_multiple_files=False)

def _is_mp4_name(name):
    return os.path.splitext(name)[1].lower() == ".mp4"

def _ffmpeg_installed():
    from shutil import which
    return which("ffmpeg") is not None

def convert_to_mp4(input_path, out_path):
    import subprocess
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        out_path
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        if proc.returncode == 0:
            return True, ""
        else:
            return False, proc.stderr.decode("utf-8", errors="ignore")
    except Exception as e:
        return False, str(e)

def detect_fps_using_cv2(path, fallback=30):
    try:
        import cv2
        cap = cv2.VideoCapture(path)
        if cap is None or not cap.isOpened():
            try: cap.release()
            except Exception: pass
            return fallback
        fps = cap.get(cv2.CAP_PROP_FPS)
        try: cap.release()
        except Exception: pass
        if fps and fps > 0 and fps < 1000:
            return float(fps)
        return float(fallback)
    except Exception:
        return float(fallback)

if video_file is not None:
    # save uploaded file to temp
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(video_file.name)[1]) as vf:
        vf.write(video_file.read())
        orig_tmp_path = vf.name

    needs_conversion = not _is_mp4_name(video_file.name)
    converted_path = None
    conv_err = ""
    if needs_conversion:
        if _ffmpeg_installed():
            st.info("Uploaded file is not MP4: attempting server-side conversion to MP4...")
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as outt:
                converted_path = outt.name
            ok, err = convert_to_mp4(orig_tmp_path, converted_path)
            conv_err = err
            if not ok:
                st.warning("ffmpeg conversion failed — will still attempt to play the original file in browser.")
                st.text_area("ffmpeg error (truncated):", conv_err[:2000])
                converted_path = orig_tmp_path
        else:
            st.warning("ffmpeg not found on server — attempting to play original file (may fail).")
            converted_path = orig_tmp_path
    else:
        converted_path = orig_tmp_path

    # detect fps
    default_fps = detect_fps_using_cv2(converted_path, fallback=30.0)

    # UI fps control
    chosen_fps = st.number_input("Playback FPS (frame step resolution)", min_value=1.0, max_value=240.0, value=float(default_fps), step=1.0)
    controlled_fps = st.checkbox("Use controlled FPS (draw frames at chosen FPS)", value=False)

    # read bytes for embedding
    try:
        with open(converted_path, "rb") as f:
            video_bytes = f.read()
    except Exception as e:
        st.error(f"Failed to read video file for embedding: {e}")
        video_bytes = None

    if video_bytes:
        b64 = base64.b64encode(video_bytes).decode()
        mime = "video/mp4"
        # player HTML: canvas-based for aspect-safe scaling; improved progress bar behaviour
        video_html = f"""
        <div id="video_container" style="width:100%; max-width:1280px; margin:auto;">
          <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
            <button id="playbtn">Play</button>
            <button id="pausebtn">Pause</button>
            <label style="margin-left:6px;">Use controlled FPS:</label>
            <input id="controlled" type="checkbox" {'checked' if controlled_fps else ''} />
            <label style="margin-left:6px;">FPS:</label>
            <input id="fps_input" type="number" min="1" max="240" value="{int(chosen_fps)}" style="width:80px;" />
            <div style="margin-left:auto; font-family: monospace;">Elapsed: <span id="vid_ts">00:00:00</span></div>
          </div>

          <video id="src_video" playsinline style="display:none;"></video>

          <div style="width:100%; display:flex; justify-content:center;">
            <canvas id="vcanvas" style="width:100%; height:auto; background:#000; border-radius:6px; max-height:820px;"></canvas>
          </div>

          <input id="seek" type="range" min="0" max="1" value="0" step="0.001" style="width:100%; margin-top:8px;" />

          <div style="display:flex; gap:12px; margin-top:6px; align-items:center;">
            <div style="font-family: monospace;">Frame: <span id="frame_idx">0</span></div>
            <div style="font-family: monospace;">/ <span id="frame_tot">0</span></div>
            <div id="error_overlay" style="display:none; padding:6px; background:#ffdede; border:1px solid #ff8080; color:#800; border-radius:6px;">
              Playback error — browser may not support this codec. Try converting to MP4 (H.264 + AAC) via ffmpeg.
            </div>
          </div>
        </div>

        <script>
        (function(){{
          const b64 = "{b64}";
          const mime = "{mime}";
          const video = document.getElementById('src_video');
          const canvas = document.getElementById('vcanvas');
          const playbtn = document.getElementById('playbtn');
          const pausebtn = document.getElementById('pausebtn');
          const ts = document.getElementById('vid_ts');
          const seek = document.getElementById('seek');
          const controlledCheckbox = document.getElementById('controlled');
          const fpsInput = document.getElementById('fps_input');
          const frameIdx = document.getElementById('frame_idx');
          const frameTot = document.getElementById('frame_tot');
          const errorOverlay = document.getElementById('error_overlay');

          function b64toBlob(b64Data, contentType) {{
            contentType = contentType || '';
            var byteCharacters = atob(b64Data);
            var byteArrays = [];
            var sliceSize = 1024;
            for (var offset = 0; offset < byteCharacters.length; offset += sliceSize) {{
              var slice = byteCharacters.slice(offset, offset + sliceSize);
              var byteNumbers = new Array(slice.length);
              for (var i = 0; i < slice.length; i++) {{
                byteNumbers[i] = slice.charCodeAt(i);
              }}
              var byteArray = new Uint8Array(byteNumbers);
              byteArrays.push(byteArray);
            }}
            return new Blob(byteArrays, {{type: contentType}});
          }}

          try {{
            const blob = b64toBlob(b64, mime);
            const url = URL.createObjectURL(blob);
            video.src = url;
          }} catch(e) {{
            errorOverlay.style.display = 'block';
            console.error('Blob creation failed', e);
            return;
          }}

          let ctx = canvas.getContext('2d');
          let vidW = 640, vidH = 360;
          let drawing = false;
          let lastDraw = 0;
          let rafId = null;
          let userIsSeeking = false;

          function resizeCanvasToContain() {{
            vidW = video.videoWidth || 640;
            vidH = video.videoHeight || 360;
            const container = document.getElementById('video_container');
            const containerWidth = container.clientWidth;
            // compute target dimensions keeping aspect ratio and not exceeding max height
            let targetW = containerWidth;
            let targetH = Math.floor(targetW * (vidH/vidW));
            const maxH = 820;
            if(targetH > maxH) {{
              targetH = maxH;
              targetW = Math.floor(targetH * (vidW/vidH));
            }}
            canvas.width = vidW;
            canvas.height = vidH;
            canvas.style.width = targetW + "px";
            canvas.style.height = targetH + "px";
          }}

          function formatTime(t) {{
            if(!isFinite(t)) return "00:00:00";
            const mins = Math.floor(t / 60);
            const secs = Math.floor(t % 60);
            const centi = Math.floor(((t - Math.floor(t)) * 100)); // centiseconds
            const pad = (n, z=2)=>('00'+n).slice(-z);
            return pad(mins)+':'+pad(secs)+':'+pad(centi);
          }}

          function drawFrame() {{
            try {{
              ctx.fillStyle = 'black';
              ctx.fillRect(0,0,canvas.width,canvas.height);
              const cw = canvas.width, ch = canvas.height;
              const scale = Math.min(cw / vidW, ch / vidH);
              const dw = Math.floor(vidW * scale);
              const dh = Math.floor(vidH * scale);
              const dx = Math.floor((cw - dw) / 2);
              const dy = Math.floor((ch - dh) / 2);
              ctx.drawImage(video, 0, 0, vidW, vidH, dx, dy, dw, dh);
            }} catch(e) {{
              // drawing may fail during seeking; ignore silently
            }}
          }}

          function updateSeekUI() {{
            if(!isFinite(video.duration) || video.duration <= 0) {{
              seek.max = 1;
              seek.value = 0;
              frameIdx.innerText = '0';
              frameTot.innerText = '0';
              return;
            }}
            const fps = Math.max(1, parseFloat(fpsInput.value || {float(default_fps)}));
            const step = 1.0 / fps;
            // set step for frame-accurate stepping
            seek.step = "" + step;
            seek.max = video.duration;
            // frame index
            const curFrame = Math.round((video.currentTime || 0) * fps);
            const totalFrames = Math.max(0, Math.round(video.duration * fps));
            frameIdx.innerText = curFrame;
            frameTot.innerText = totalFrames;
          }}

          // RAF loop for controlled drawing when enabled
          function loop(now) {{
            if(!drawing) {{
              rafId = requestAnimationFrame(loop);
              return;
            }}
            const fps = Math.max(1, parseFloat(fpsInput.value || {float(default_fps)}));
            const interval = 1000 / fps;
            if(performance.now() - lastDraw >= interval) {{
              drawFrame();
              lastDraw = performance.now();
            }}
            ts.innerText = formatTime(video.currentTime || 0);
            seek.value = (video.currentTime || 0);
            updateSeekUI();
            rafId = requestAnimationFrame(loop);
          }}

          // Play / Pause controls
          playbtn.addEventListener('click', ()=> {{
            video.play().catch(()=>{{}});
            drawing = controlledCheckbox.checked;
          }});
          pausebtn.addEventListener('click', ()=> {{
            video.pause();
            drawing = false;
            drawFrame(); // render paused frame immediately
          }});

          // Seek interactions:
          // - 'input' fires continuously while dragging: we set video.currentTime to immediately preview the frame
          // - 'change' finalizes (already same action)
          // This allows dragging to frame-accurate times while paused or playing.
          seek.addEventListener('input', (ev)=> {{
            userIsSeeking = true;
            const t = parseFloat(ev.target.value || 0);
            try {{ video.currentTime = t; }} catch(e){{}}
            // update UI immediately
            ts.innerText = formatTime(t);
            updateSeekUI();
            drawFrame();
          }});
          seek.addEventListener('change', (ev)=> {{
            userIsSeeking = false;
            const t = parseFloat(ev.target.value || 0);
            try {{ video.currentTime = t; }} catch(e){{}}
            ts.innerText = formatTime(t);
            updateSeekUI();
            drawFrame();
          }});

          // Allow pointerup/touchend globally to finalize seeking (in case browser doesn't fire change)
          window.addEventListener('pointerup', ()=>{{ userIsSeeking = false; }});
          window.addEventListener('touchend', ()=>{{ userIsSeeking = false; }});

          controlledCheckbox.addEventListener('change', ()=> {{
            drawing = controlledCheckbox.checked;
            if(drawing) video.play().catch(()=>{{}});
            else video.pause();
          }});

          fpsInput.addEventListener('change', ()=> {{
            updateSeekUI();
          }});

          window.addEventListener('resize', ()=>{{ resizeCanvasToContain(); }});

          video.addEventListener('error', (ev)=> {{
            console.error('Video error', ev);
            errorOverlay.style.display = 'block';
          }});

          video.addEventListener('loadedmetadata', ()=> {{
            resizeCanvasToContain();
            seek.max = video.duration || 0;
            updateSeekUI();
          }});

          video.addEventListener('loadeddata', ()=> {{
            resizeCanvasToContain();
            seek.max = video.duration || 0;
            updateSeekUI();
            video.pause();
            drawFrame();
          }});

          // when time updates (natural playback), update UI if not actively dragging
          video.addEventListener('timeupdate', ()=> {{
            if(!userIsSeeking) {{
              ts.innerText = formatTime(video.currentTime || 0);
              seek.value = (video.currentTime || 0);
              updateSeekUI();
              if(!controlledCheckbox.checked) drawFrame();
            }}
          }});

          // Start RAF loop
          if(!rafId) rafId = requestAnimationFrame(loop);
        }})();
        </script>
        """
        components.html(video_html, height=900, scrolling=False)

    # cleanup temp files (converted/orig)
    try:
        if orig_tmp_path and os.path.exists(orig_tmp_path):
            os.remove(orig_tmp_path)
    except Exception:
        pass
    try:
        if converted_path and converted_path != orig_tmp_path and os.path.exists(converted_path):
            os.remove(converted_path)
    except Exception:
        pass


# ---------------------------
# Load MF4 -> DataFrame
# ---------------------------
try:
    mdf = MDF(tmp_path)
    df = mdf.to_dataframe(time_from_zero=True)
except Exception as e:
    st.error(f"Failed to read MDF/MF4 file: {e}")
    st.stop()

df = df.copy()
df.columns = [c if isinstance(c, str) else c[0] for c in df.columns]
if 'Time' not in df.columns:
    df['Time'] = df.index.astype(float)
try:
    fs = 1.0 / np.mean(np.diff(df['Time'].astype(float)))
except Exception:
    fs = 100.0
st.write(f"Loaded {len(df)} samples @ {fs:.1f} Hz")

# ---------------------------
# Sidebar
# ---------------------------
with st.sidebar:
    selected_feature = st.selectbox("Select Feature", FEATURES, index=0)
    kpi_display = get_kpi_display_list(selected_feature)
    if kpi_display:
        selected_kpi_display = st.selectbox(
            "Select KPI (number: description)", kpi_display, index=0
        )
        selected_kpi_num = int(selected_kpi_display.split(':')[0])
        selected_kpi_desc = FEATURE_KPI_DEFS[selected_feature][selected_kpi_num][1]
    else:
        selected_kpi_num = 1
        selected_kpi_desc = "Custom"
    me_version = st.text_input("Mobileye Version (6/8)", value="6")
    show_debug = st.checkbox("Show debug diagnostics (jerk/acc stats)", value=False)

# ---------------------------
# Obstacle selection
# ---------------------------
obs_num = "1"
if selected_feature in ['ACC', 'iACC', 'SPA', 'ALCA', 'HBA']:
    st.write("### Obstacle scan")
    sample_time = float(df['Time'].iloc[min(100, len(df) - 1)])
    objects = scan_obstacles(df, sample_time)
    if objects:
        st.write("Detected objects:")
        cols_det = st.columns(4)
        for i, obj in enumerate(objects):
            cols_det[i % 4].write(f"**ID {obj['id']}**: x={obj['x']:.2f} m, y={obj['y']:.2f} m")
        lane_threshold = 1.8
        in_lane_forward = [o for o in objects if abs(o['y']) < lane_threshold and o['x'] > 0]
        forward_objects = [o for o in objects if o['x'] > 0]
        if in_lane_forward:
            candidates = sorted(in_lane_forward, key=lambda o: o['x'])
        elif forward_objects:
            candidates = sorted(forward_objects, key=lambda o: o['x'])
        else:
            candidates = sorted(objects, key=lambda o: abs(o['x']))
        default_rec = candidates[0]['id']
        ids = [o['id'] for o in objects]
        default_index = ids.index(default_rec) if default_rec in ids else 0
        obs_num = st.selectbox(
            "Select Obstacle ID (default: nearest in-lane forward)",
            ids,
            index=default_index
        )
    else:
        st.info("No obstacles detected. Using default ID = 1")

# ---------------------------
# Preprocess signals
# ---------------------------
with st.spinner("Preprocessing signals..."):
    df, signal_map, col_map = preprocess_signals(df, fs, obs_num, selected_feature)

# ---------------------------
# Plotting signals
# ---------------------------
feature_signals = FEATURE_SIGNAL_MAP.get(selected_feature, [])
available_signals = []
for sig in feature_signals:
    mapped = signal_map.get(sig)
    if (isinstance(mapped, str) and mapped in df.columns) or (sig in df.columns):
        available_signals.append(sig)

st.write("### Available signals")
selected_signals = st.multiselect(
    "Select signals to plot (tick to include)",
    available_signals,
    default=available_signals
)

if selected_signals:
    max_points = 4500
    step = max(1, int(len(df) / max_points))
    df_plot = df.iloc[::step].reset_index(drop=True)
    num_plots = len(selected_signals)
    fig = make_subplots(
        rows=num_plots, cols=1,
        shared_xaxes=True, vertical_spacing=0.03,
        subplot_titles=selected_signals
    )
    for idx, sig in enumerate(selected_signals, start=1):
        col = signal_map.get(sig) if signal_map.get(sig) in df_plot.columns else sig
        if isinstance(col, str) and col in df_plot.columns:
            y = df_plot[col]
        else:
            y = df_plot.get(sig, np.zeros(len(df_plot)))
        fig.add_trace(
            go.Scatter(
                x=df_plot['Time'],
                y=y,
                mode='lines',
                name=sig,
                hovertemplate='<b>Time</b>: %{x:.2f}s<br><b>Value</b>: %{y:.4f}<extra></extra>'
            ),
            row=idx,
            col=1
        )
        fig.update_yaxes(title_text=sig, row=idx, col=1)
    fig.update_xaxes(title_text="Time (s)", row=num_plots, col=1)
    fig.update_layout(
        height=min(250 * num_plots, 1400),
        showlegend=False,
        hovermode='x unified',
        title_text=f"{selected_feature}: Selected signals"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No signals selected for plotting")

# ---------------------------
# Debug
# ---------------------------
if show_debug:
    st.write("### Debug diagnostics (jerk & accel summaries)")

    def col_stats(name):
        if name in df.columns:
            arr = np.asarray(df[name], dtype=float)
            return {
                'mean': float(np.mean(arr)),
                'std': float(np.std(arr)),
                'min': float(np.min(arr)),
                'max': float(np.max(arr)),
                'unique_count': int(len(np.unique(np.round(arr, 8))))
            }
        return None

    cols_dbg = st.columns(3)
    cols_dbg[0].write("**Filt_Acc_X**"); cols_dbg[0].write(col_stats('Filt_Acc_X'))
    cols_dbg[1].write("**Jerk_X**"); cols_dbg[1].write(col_stats('Jerk_X'))
    cols_dbg[2].write("**SV_Accel_X_raw**"); cols_dbg[2].write(col_stats('SV_Accel_X_raw'))
    cols_dbg2 = st.columns(3)
    cols_dbg2[0].write("**Filt_Acc_Y**"); cols_dbg2[0].write(col_stats('Filt_Acc_Y'))
    cols_dbg2[1].write("**Jerk_Y**"); cols_dbg2[1].write(col_stats('Jerk_Y'))
    cols_dbg2[2].write("**SV_Accel_Y_raw**"); cols_dbg2[2].write(col_stats('SV_Accel_Y_raw'))

# ---------------------------
# Persistent Analysis UI
# ---------------------------
if 'analysis_started' not in st.session_state:
    st.session_state.analysis_started = False
if 'analysis_saved' not in st.session_state:
    st.session_state.analysis_saved = False
if 'selected_kpi_num' not in st.session_state:
    st.session_state.selected_kpi_num = selected_kpi_num

start_col, reset_col = st.columns([1, 1])
if start_col.button("Start Analysis"):
    st.session_state.analysis_started = True
    st.session_state.analysis_saved = False
    st.session_state.selected_kpi_num = selected_kpi_num

if reset_col.button("Reset Analysis"):
    st.session_state.analysis_started = False
    st.session_state.analysis_saved = False
    if 'poi1_str' in st.session_state:
        del st.session_state['poi1_str']
    if 'poi2_str' in st.session_state:
        del st.session_state['poi2_str']

if st.session_state.analysis_started:
    kpi_num_now = st.session_state.get('selected_kpi_num', selected_kpi_num)
    kpi_desc_now = FEATURE_KPI_DEFS.get(selected_feature, {}).get(kpi_num_now, ("", ""))[1]
    st.markdown(f"### Analysis window — KPI **{kpi_num_now}** : {kpi_desc_now}")

    poi1_str = st.text_input(
        "POI 1 (Start) [s] — enter numeric",
        value=st.session_state.get('poi1_str', ""),
        key="poi1_input"
    )
    poi2_str = st.text_input(
        "POI 2 (End) [s] — enter numeric",
        value=st.session_state.get('poi2_str', ""),
        key="poi2_input"
    )
    st.session_state['poi1_str'] = poi1_str
    st.session_state['poi2_str'] = poi2_str

    # Preview cropped
    if st.button("Preview Cropped (no save)"):
        try:
            poi1_p = float(poi1_str)
            poi2_p = float(poi2_str)
        except Exception:
            st.error("POI values must be numeric for preview.")
            poi1_p = poi2_p = None
        if poi1_p is not None:
            if poi2_p <= poi1_p:
                st.error("POI2 must be greater than POI1 for preview.")
            else:
                pad = max(1.0, min((poi2_p - poi1_p) * 0.25, 10.0))
                start_t = max(float(df['Time'].min()), poi1_p - pad)
                end_t = min(float(df['Time'].max()), poi2_p + pad)
                df_crop = df[
                    (df['Time'] >= start_t) & (df['Time'] <= end_t)
                ].reset_index(drop=True)
                st.write(f"Preview cropped: {start_t:.3f}s → {end_t:.3f}s (pad {pad:.2f}s)")
                fig_crop = make_subplots(
                    rows=3, cols=1,
                    shared_xaxes=True,
                    row_heights=[0.4, 0.3, 0.3],
                    subplot_titles=["Speed", "Long Accel/Jerk", "Lat Accel/Jerk"]
                )
                if col_map['SV_Speed'] and col_map['SV_Speed'] in df_crop.columns:
                    fig_crop.add_trace(
                        go.Scatter(
                            x=df_crop['Time'],
                            y=df_crop[col_map['SV_Speed']],
                            name='SV Speed'
                        ),
                        row=1, col=1
                    )
                if 'TV_Speed' in df_crop.columns:
                    fig_crop.add_trace(
                        go.Scatter(
                            x=df_crop['Time'],
                            y=df_crop['TV_Speed'],
                            name='TV Speed',
                            opacity=0.7
                        ),
                        row=1, col=1
                    )
                if 'Filt_Acc_X' in df_crop.columns:
                    fig_crop.add_trace(
                        go.Scatter(
                            x=df_crop['Time'],
                            y=df_crop['Filt_Acc_X'],
                            name='Filt Long Acc'
                        ),
                        row=2, col=1
                    )
                if 'Jerk_X' in df_crop.columns:
                    fig_crop.add_trace(
                        go.Scatter(
                            x=df_crop['Time'],
                            y=df_crop['Jerk_X'],
                            name='Jerk_X',
                            opacity=0.8
                        ),
                        row=2, col=1
                    )
                if 'Filt_Acc_Y' in df_crop.columns:
                    fig_crop.add_trace(
                        go.Scatter(
                            x=df_crop['Time'],
                            y=df_crop['Filt_Acc_Y'],
                            name='Filt Lat Acc'
                        ),
                        row=3, col=1
                    )
                if 'Jerk_Y' in df_crop.columns:
                    fig_crop.add_trace(
                        go.Scatter(
                            x=df_crop['Time'],
                            y=df_crop['Jerk_Y'],
                            name='Jerk_Y',
                            opacity=0.8
                        ),
                        row=3, col=1
                    )
                fig_crop.add_vline(x=poi1_p, line=dict(color='green', dash='dash'))
                fig_crop.add_vline(x=poi2_p, line=dict(color='red', dash='dash'))
                fig_crop.add_vrect(
                    x0=poi1_p, x1=poi2_p,
                    fillcolor="yellow", opacity=0.12
                )
                fig_crop.update_layout(height=700, showlegend=True)
                st.plotly_chart(fig_crop, use_container_width=True)

    # Compute KPI & Preview
    if st.button("Compute KPI & Preview"):
        try:
            poi1 = float(poi1_str)
            poi2 = float(poi2_str)
        except Exception:
            st.error("POI values must be numeric to compute KPI.")
            st.stop()
        if poi2 <= poi1:
            st.error("POI2 must be greater than POI1.")
            st.stop()
        mask = (df['Time'] >= poi1) & (df['Time'] <= poi2)
        slice_df = df.loc[mask]
        if slice_df.empty:
            st.error("Selected POI range is empty.")
            st.stop()

        computed = compute_kpi_values(
            selected_feature,
            st.session_state.get('selected_kpi_num', selected_kpi_num),
            slice_df
        )

        def snap_global(t, col):
            try:
                idx = (np.abs(df['Time'] - t)).argmin()
                return float(df[col].iloc[idx]) if col in df.columns else 0
            except Exception:
                return 0

        sv_col = col_map.get('SV_Speed')
        if sv_col:
            computed["POI1 SV Speed GPS [kmph]"] = round(snap_global(poi1, sv_col), 2)
            computed["POI2 SV Speed GPS [kmph]"] = round(snap_global(poi2, sv_col), 2)
        if 'TV_Speed' in df.columns:
            computed["POI1 TV Speed [kmph]"] = round(snap_global(poi1, 'TV_Speed'), 2)
            computed["POI2 TV Speed [kmph]"] = round(snap_global(poi2, 'TV_Speed'), 2)
        tgt_col = col_map.get('Tgt_Dist_X')
        if tgt_col:
            computed["POI1 Headway [m]"] = round(snap_global(poi1, tgt_col), 2)
            computed["POI2 Headway [m]"] = round(snap_global(poi2, tgt_col), 2)
        if 'Filt_Acc_X' in df.columns:
            computed["POI1 Long. Acc [m/s2]"] = round(snap_global(poi1, 'Filt_Acc_X'), 2)
            computed["POI2 Long. Acc [m/s2]"] = round(snap_global(poi2, 'Filt_Acc_X'), 2)
        if 'Jerk_X' in df.columns:
            computed["POI1 Long. Jerk [m/s3]"] = round(snap_global(poi1, 'Jerk_X'), 2)
            computed["POI2 Long. Jerk [m/s3]"] = round(snap_global(poi2, 'Jerk_X'), 2)
        if 'Timegap' in df.columns:
            computed["POI1 Timegap [s]"] = round(snap_global(poi1, 'Timegap'), 3)
            computed["POI2 Timegap [s]"] = round(snap_global(poi2, 'Timegap'), 3)
        if 'TTC' in df.columns:
            computed["POI1 TTC [s]"] = round(snap_global(poi1, 'TTC'), 3)
            computed["POI2 TTC [s]"] = round(snap_global(poi2, 'TTC'), 3)

        st.write("### Computed KPI values (selected KPI only)")
        if computed:
            for k in sorted(computed.keys()):
                st.write(f"**{k}** : {computed[k]}")
        else:
            st.info("No KPI values computed (empty slice or signals missing).")

        pad = max(1.0, min((poi2 - poi1) * 0.25, 10.0))
        start_t = max(float(df['Time'].min()), poi1 - pad)
        end_t = min(float(df['Time'].max()), poi2 + pad)
        df_crop = df[(df['Time'] >= start_t) & (df['Time'] <= end_t)].reset_index(drop=True)
        fig_crop = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            row_heights=[0.4, 0.3, 0.3],
            subplot_titles=["Speed", "Long Accel/Jerk", "Lat Accel/Jerk"]
        )
        if col_map['SV_Speed'] and col_map['SV_Speed'] in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'],
                    y=df_crop[col_map['SV_Speed']],
                    name='SV Speed'
                ),
                row=1, col=1
            )
        if 'TV_Speed' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'],
                    y=df_crop['TV_Speed'],
                    name='TV Speed',
                    opacity=0.7
                ),
                row=1, col=1
            )
        if 'Filt_Acc_X' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'],
                    y=df_crop['Filt_Acc_X'],
                    name='Filt Long Acc'
                ),
                row=2, col=1
            )
        if 'Jerk_X' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'],
                    y=df_crop['Jerk_X'],
                    name='Jerk_X',
                    opacity=0.8
                ),
                row=2, col=1
            )
        if 'Filt_Acc_Y' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'],
                    y=df_crop['Filt_Acc_Y'],
                    name='Filt Lat Acc'
                ),
                row=3, col=1
            )
        if 'Jerk_Y' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'],
                    y=df_crop['Jerk_Y'],
                    name='Jerk_Y',
                    opacity=0.8
                ),
                row=3, col=1
            )
        for r in range(1, 4):
            fig_crop.add_vline(x=poi1, line=dict(color='green', dash='dash'), row=r, col=1)
            fig_crop.add_vline(x=poi2, line=dict(color='red', dash='dash'), row=r, col=1)
            fig_crop.add_vrect(x0=poi1, x1=poi2, fillcolor="yellow", opacity=0.12, row=r, col=1)
        fig_crop.update_layout(
            height=750,
            showlegend=True,
            title_text=f"KPI {kpi_num_now}: {kpi_desc_now}"
        )
        st.plotly_chart(fig_crop, use_container_width=True)

    # Save Results
    if st.button("Save Results"):
        try:
            poi1 = float(st.session_state.get('poi1_str', ''))
            poi2 = float(st.session_state.get('poi2_str', ''))
        except Exception:
            st.error("POI values must be numeric. Please enter valid numbers for POI1 and POI2.")
            st.stop()
        if poi2 <= poi1:
            st.error("POI2 must be greater than POI1. Please correct the values.")
            st.stop()
        mask = (df['Time'] >= poi1) & (df['Time'] <= poi2)
        slice_df = df.loc[mask]
        if slice_df.empty:
            st.error("Selected POI range is empty. Choose different POI values.")
            st.stop()

        computed = compute_kpi_values(
            selected_feature,
            st.session_state.get('selected_kpi_num', selected_kpi_num),
            slice_df
        )

        def snap_global(t, col):
            try:
                idx = (np.abs(df['Time'] - t)).argmin()
                return float(df[col].iloc[idx]) if col in df.columns else 0
            except Exception:
                return 0

        sv_col = col_map.get('SV_Speed')
        if sv_col:
            computed["POI1 SV Speed GPS [kmph]"] = round(snap_global(poi1, sv_col), 2)
            computed["POI2 SV Speed GPS [kmph]"] = round(snap_global(poi2, sv_col), 2)
            computed["SV Speed Range POI1"] = get_speed_range_text(computed.get("POI1 SV Speed GPS [kmph]", 0))
            computed["SV Speed Range POI2"] = get_speed_range_text(computed.get("POI2 SV Speed GPS [kmph]", 0))
        if 'TV_Speed' in df.columns:
            computed["POI1 TV Speed [kmph]"] = round(snap_global(poi1, 'TV_Speed'), 2)
            computed["POI2 TV Speed [kmph]"] = round(snap_global(poi2, 'TV_Speed'), 2)
            computed["TV Speed Range POI1"] = get_speed_range_text(computed.get("POI1 TV Speed [kmph]", 0))
            computed["TV Speed Range POI2"] = get_speed_range_text(computed.get("POI2 TV Speed [kmph]", 0))
        tgt_col = col_map.get('Tgt_Dist_X')
        if tgt_col:
            computed["POI1 Headway [m]"] = round(snap_global(poi1, tgt_col), 2)
            computed["POI2 Headway [m]"] = round(snap_global(poi2, tgt_col), 2)
        if 'Timegap' in df.columns:
            computed["POI1 Timegap [s]"] = round(snap_global(poi1, 'Timegap'), 3)
            computed["POI2 Timegap [s]"] = round(snap_global(poi2, 'Timegap'), 3)
        if 'TTC' in df.columns:
            computed["POI1 TTC [s]"] = round(snap_global(poi1, 'TTC'), 3)
            computed["POI2 TTC [s]"] = round(snap_global(poi2, 'TTC'), 3)
        if 'Filt_Acc_X' in df.columns:
            computed["POI1 Long. Acc [m/s2]"] = round(snap_global(poi1, 'Filt_Acc_X'), 2)
            computed["POI2 Long. Acc [m/s2]"] = round(snap_global(poi2, 'Filt_Acc_X'), 2)
        if 'Jerk_X' in df.columns:
            computed["POI1 Long. Jerk [m/s3]"] = round(snap_global(poi1, 'Jerk_X'), 2)
            computed["POI2 Long. Jerk [m/s3]"] = round(snap_global(poi2, 'Jerk_X'), 2)

        # Build row with CSV columns first, then KPI columns
        row = {}

        # 1) CSV columns in original order
        for c in csv_cols:
            if matched_csv_row is not None and c in matched_csv_row.index:
                val = matched_csv_row[c]
                if pd.isna(val):
                    val = ""
                row[c] = val
            else:
                row[c] = ""

        # 2) KPI / ADAS columns
        for col in EXCEL_COLUMNS:
            row[col] = 0

        # base metadata
        row["File Number"] = original_mf4_name
        kpi_num_to_save = st.session_state.get('selected_kpi_num', selected_kpi_num)
        kpi_tag, kpi_desc = FEATURE_KPI_DEFS.get(
            selected_feature, {}
        ).get(kpi_num_to_save, ("Unknown", "Custom"))
        row["Test Case No."] = kpi_tag
        row["Tag"] = kpi_tag
        row["Description"] = kpi_desc
        row["Feature"] = selected_feature
        row["Obstacle ID"] = obs_num
        row["Mobileye Ver"] = me_version
        row["TPOI1"] = round(poi1, 3)
        row["TPOI2"] = round(poi2, 3)
        row["Duration [s]"] = round(poi2 - poi1, 3)

        selected_columns = select_columns_for_kpi(kpi_desc)
        for col in selected_columns:
            if col in computed:
                row[col] = computed[col]

        # Final column order: CSV columns + EXCEL_COLUMNS (no duplicates)
        final_cols = []
        for c in csv_cols:
            if c not in final_cols:
                final_cols.append(c)
        for c in EXCEL_COLUMNS:
            if c not in final_cols:
                final_cols.append(c)

        new_df = pd.DataFrame([row], columns=final_cols)
        out_file = os.path.join(os.getcwd(), MASTER_EXCEL_NAME)

        if os.path.exists(out_file):
            try:
                old = pd.read_excel(out_file, engine='openpyxl')
                union_cols = []
                for c in final_cols:
                    if c in old.columns or c in new_df.columns:
                        union_cols.append(c)
                for c in old.columns:
                    if c not in union_cols:
                        union_cols.append(c)
                old_r = old.reindex(columns=union_cols)
                new_r = new_df.reindex(columns=union_cols)
                comb = pd.concat([old_r, new_r], ignore_index=True)
                if 'File Number' in comb.columns and 'Test Case No.' in comb.columns:
                    comb = comb.drop_duplicates(
                        subset=['File Number', 'Test Case No.'], keep='last'
                    )
                comb.to_excel(out_file, index=False, engine='openpyxl')
                st.success(f"✓ Updated: {out_file}")
                final_df = comb
            except Exception as e:
                st.error(f"Save Error: {e}")
                final_df = new_df
        else:
            try:
                new_df.to_excel(out_file, index=False, engine='openpyxl')
                st.success(f"✓ Created: {out_file}")
                final_df = new_df
            except Exception as e:
                st.error(f"Save Error: {e}")
                final_df = new_df

        buf = io.BytesIO()
        final_df.to_excel(buf, index=False, engine='openpyxl')
        buf.seek(0)
        st.download_button(
            "Download results (xlsx)",
            data=buf,
            file_name=MASTER_EXCEL_NAME,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        pad = max(1.0, min((poi2 - poi1) * 0.25, 10.0))
        start_t = max(float(df['Time'].min()), poi1 - pad)
        end_t = min(float(df['Time'].max()), poi2 + pad)
        df_crop = df[(df['Time'] >= start_t) & (df['Time'] <= end_t)].reset_index(drop=True)
        st.write(f"#### Summary plot (cropped): {start_t:.3f}s → {end_t:.3f}s (padding {pad:.2f}s)")
        fig_crop = make_subplots(
            rows=3, cols=1, shared_xaxes=True,
            row_heights=[0.4, 0.3, 0.3],
            subplot_titles=["Speed", "Long Accel/Jerk", "Lat Accel/Jerk"]
        )
        if col_map['SV_Speed'] and col_map['SV_Speed'] in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'], y=df_crop[col_map['SV_Speed']], name='SV Speed'
                ),
                row=1, col=1
            )
        if 'TV_Speed' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'], y=df_crop['TV_Speed'], name='TV Speed', opacity=0.7
                ),
                row=1, col=1
            )
        if 'Filt_Acc_X' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'], y=df_crop['Filt_Acc_X'], name='Filt Long Acc'
                ),
                row=2, col=1
            )
        if 'Jerk_X' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'], y=df_crop['Jerk_X'], name='Jerk_X', opacity=0.8
                ),
                row=2, col=1
            )
        if 'Filt_Acc_Y' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'], y=df_crop['Filt_Acc_Y'], name='Filt Lat Acc'
                ),
                row=3, col=1
            )
        if 'Jerk_Y' in df_crop.columns:
            fig_crop.add_trace(
                go.Scatter(
                    x=df_crop['Time'], y=df_crop['Jerk_Y'], name='Jerk_Y', opacity=0.8
                ),
                row=3, col=1
            )
        for r in range(1, 4):
            fig_crop.add_vline(x=poi1, line=dict(color='green', dash='dash'), row=r, col=1)
            fig_crop.add_vline(x=poi2, line=dict(color='red', dash='dash'), row=r, col=1)
            fig_crop.add_vrect(x0=poi1, x1=poi2, fillcolor="yellow", opacity=0.12, row=r, col=1)
        fig_crop.update_layout(
            height=750,
            showlegend=True,
            title_text=f"{kpi_tag}: {kpi_desc}"
        )
        st.plotly_chart(fig_crop, use_container_width=True)
        st.session_state.analysis_saved = True

# cleanup tmp file
try:
    os.remove(tmp_path)
except Exception:
    pass
