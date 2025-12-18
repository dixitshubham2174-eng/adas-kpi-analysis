# adas_kpi_mappings.py
"""
ADAS KPI mappings and feature-level signal lists.

Place this file in the same directory as your main script and import:
from adas_kpi_mappings import FEATURES, FEATURE_KPI_DEFS, FEATURE_SIGNAL_MAP
"""

FEATURES = [
    "ACC", "iACC", "LCF", "SPA", "ALCA", "LKA", "LDW", "TSR", "HBA"
]

# Keep ACC unchanged (your original mapping)
FEATURE_KPI_DEFS = {
    'ACC': {
        1: ("ACC_KPI_001", "Avg, Max., Min. Headway (Constant Target)"),
        2: ("ACC_KPI_002", "Max., Min. Headway (Accelerating Target)"),
        3: ("ACC_KPI_003", "Avg, Max. Acceleration (Accelerating Target)"),
        4: ("ACC_KPI_004", "Avg, Max. Positive Jerk"),
        5: ("ACC_KPI_005", "Time Lag (TV Accel)"),
        6: ("ACC_KPI_006", "Max., Min. Headway (Decelerating Target)"),
        7: ("ACC_KPI_007", "Time Lag (TV Decel)"),
        8: ("ACC_KPI_008", "Avg, Max. Deceleration"),
        9: ("ACC_KPI_009", "Avg, Max. Negative Jerk"),
        10: ("ACC_KPI_010", "Headway/Time Gap (Stop & Go)"),
        11: ("ACC_KPI_011", "Residual gap in standstill"),
        12: ("ACC_KPI_012", "Max, Min, Avg timegap (Cut-In)"),
        13: ("ACC_KPI_013", "Max., Min., Avg. Lateral Dist (Cut-In)"),
        14: ("ACC_KPI_014", "Min. time gap (Cut-In)"),
        15: ("ACC_KPI_015", "Headway recovery time"),
        16: ("ACC_KPI_016", "Speed Overshoot/Undershoot"),
        17: ("ACC_KPI_017", "Speed Error w.r.t Set Speed"),
        18: ("ACC_KPI_018", "Speed Error (Incline/Decline)"),
        19: ("ACC_KPI_019", "Avg, Max. Accel (Cruise)"),
        20: ("ACC_KPI_020", "Avg, Max. Decel (Cruise)"),
        21: ("ACC_KPI_021", "Avg, Max. Pos Jerk (Cruise)"),
        22: ("ACC_KPI_022", "Avg, Max. Neg Jerk (Cruise)"),
        23: ("ACC_KPI_023", "TTC (Slower Target)"),
        24: ("ACC_KPI_024", "Decel (Curve Speed Red.)"),
        25: ("ACC_KPI_025", "Neg Jerk (Curve Speed Red.)"),
        26: ("ACC_KPI_026", "Lat Accel (Curve Speed Red.)"),
        27: ("ACC_KPI_027", "Max. Deactivation Jerk"),
        28: ("ACC_KPI_028", "False Positives (FP)/km"),
        29: ("ACC_KPI_029", "False Negatives (FN)/km"),
        30: ("ACC_KPI_030", "Min. Pedal for override"),
        31: ("ACC_KPI_031", "ACC Timeout (Override)"),
        32: ("ACC_KPI_032", "Time to reach target speed"),
        33: ("ACC_KPI_033", "Time to recover speed (Cut-out)")
    },

    # iACC: expanded KPIs provided by you
    'iACC': {
        1: ("iACC_KPI_001", "False Positives/km (urban, inter-urban and highway)"),
        2: ("iACC_KPI_002", "False Negatives/km (urban, inter-urban and highway)"),
        3: ("iACC_KPI_003", "Distance w.r.t. speed limit sign at which upcoming lower speed limit is detected"),
        4: ("iACC_KPI_004", "Upcoming lower speed limit adoption request distance w.r.t. to speed limit sign"),
        5: ("iACC_KPI_005", "Distance w.r.t. speed limit sign at which upcoming higher speed limit is detected"),
        6: ("iACC_KPI_006", "Higher speed limit adoption request distance/time w.r.t. to speed limit sign"),
        7: ("iACC_KPI_007", "Duration of driver approval notification"),
        8: ("iACC_KPI_008", "Speed Control Initiation Latency after driver approval"),
        9: ("iACC_KPI_009", "Automatic higher speed limit adoption latency after crossing speed limit"),
        10: ("iACC_KPI_010", "Automatic lower speed limit adoption distance w.r.t to the speed limit sign"),
        11: ("iACC_KPI_011", "Speed Control Initiation Latency after automatic speed limit adoption"),
        12: ("iACC_KPI_012", "RMS, Peak Deceleration during Speed Control"),
        13: ("iACC_KPI_013", "RMS, Peak Negative Jerk during Speed Control"),
        14: ("iACC_KPI_014", "RMS, Peak Acceleration during Speed Control"),
        15: ("iACC_KPI_015", "RMS, Peak Positive Jerk during Speed Control"),
        16: ("iACC_KPI_016", "iACC minimum operating speed"),
        17: ("iACC_KPI_017", "iACC maximum operating speed"),
        18: ("iACC_KPI_018", "Maximum overspeed duration after crossing speed limit sign"),
        19: ("iACC_KPI_019", "Acc. Pedal Displacement for iACC override")
    },

    # LCF list (user-provided)
    'LCF': {
        1: ("KPI_LCF_001", "SV Minimum activation speed for LCF"),
        2: ("KPI_LCF_002", "SV minimum Deactivation speed for LCF"),
        3: ("KPI_LCF_003", "SV max. Operating speed for LCF"),
        4: ("KPI_LCF_004", "TTC at DLO activates (as a Function of relative speed)"),
        5: ("KPI_LCF_005", "Relative Long distance at which DLO activates"),
        6: ("KPI_LCF_006", "Relative Long distance at which DLO Deactivates"),
        7: ("KPI_LCF_007", "Avg max lateral distance from lane marking when DLO activates"),
        8: ("KPI_LCF_008", "Total number of False Positive [System detects lane when no valid lane exists]"),
        9: ("KPI_LCF_009", "Total number of False Negative [System fails to detect valid lane]"),
        10: ("KPI_LCF_010", "Maximum error to the center of the lane [Consistency of lane centering]"),
        11: ("KPI_LCF_011", "Maximum steering override effort"),
        12: ("KPI_LCF_012", "Maximum recorded lateral acceleration"),
        13: ("KPI_LCF_013", "Maximum recorded lateral jerk"),
        14: ("KPI_LCF_014", "Minimum speed tested for driver hands off visual warning"),
        15: ("KPI_LCF_015", "Time conditions for driver hands off visual warning"),
        16: ("KPI_LCF_016", "No. of times Driver takeover requests")
    },

    # SPA (user-provided)
    'SPA': {
        1: ("SPA_KPI_001", "SV Minimum activation speed for SPA"),
        2: ("SPA_KPI_002", "SV minimum Deactivation speed for SPA"),
        3: ("SPA_KPI_003", "SV max. Operating speed for SPA"),
        4: ("SPA_KPI_004", "Total number of False Positive [System detects lane/target when no valid lane exists]"),
        5: ("SPA_KPI_005", "Total number of False Negative [System fails to detect valid lane]"),
        6: ("SPA_KPI_006", "Maximum error to the center of the lane [Consistency of lane centering]"),
        7: ("SPA_KPI_007", "Maximum steering override effort"),
        8: ("SPA_KPI_008", "Avg. Maximum recorded lateral acceleration"),
        9: ("SPA_KPI_009", "RMS Maximum recorded lateral jerk"),
        10: ("SPA_KPI_010", "Avg. Maximum recorded longitudinal acceleration"),
        11: ("SPA_KPI_011", "RMS Maximum recorded longitudinal jerk"),
        12: ("SPA_KPI_012", "Minimum speed tested for driver hands off visual warning"),
        13: ("SPA_KPI_013", "Time conditions for driver hands off visual warning"),
        14: ("SPA_KPI_014", "No. of times Driver takeover requests"),
        15: ("SPA_KPI_015", "Average, Max. SV Speed Overshoot/Undershoot w.r.t. Set Speed in Cruise Mode on flat road"),
        16: ("SPA_KPI_016", "Max. SV Speed error w.r.t. set speed in Cruise Mode on decline and incline - road"),
        17: ("SPA_KPI_017", "Maximum Deviation from Set speed on Curved road"),
        18: ("SPA_KPI_018", "Avg, Max., Min. SPA Headway/Time Gap in Follow Mode vs SV Speed (Constant Speed Target)"),
        19: ("SPA_KPI_019", "Max., Min. SPA Headway/Time Gap in Follow Mode vs SV Speed (Accelerating Target)"),
        20: ("SPA_KPI_020", "Average, Max. Acceleration in Follow Mode (Accelerating Target)"),
        21: ("SPA_KPI_021", "Average, Max. Positive Jerk in Follow Mode (Accelerating Target)"),
        22: ("SPA_KPI_022", "Time Lag in responding to TV Acceleration"),
        23: ("SPA_KPI_023", "Max., Min. SPA Headway/Time Gap in Follow Mode vs SV Speed (Decelerating Target)"),
        24: ("SPA_KPI_024", "Time Lag in responding to TV Deceleration"),
        25: ("SPA_KPI_025", "Average, Max. Deceleration in Follow Mode"),
        26: ("SPA_KPI_026", "RMS, Max. Negative Jerk in Follow Mode"),
        27: ("SPA_KPI_027", "Avg, Max., Min. ACC Headway/Time Gap in Stop & Go Mode vs SV Speed"),
        28: ("SPA_KPI_028", "Residual gap in standstill condition during Stop and Go"),
        29: ("SPA_KPI_029", "Max, Min, Avg timegap between SV and TV at which ACC reacts to a Cut-In"),
        30: ("SPA_KPI_030", "Max., Min., Avg. Lateral Distance between SV and TV at which ACC reacts to a Cut-In"),
        31: ("SPA_KPI_031", "Min. time gap measured during Cut-In scenarios"),
        32: ("SPA_KPI_032", "Headway recovery time during Cut In scenarios"),
        33: ("SPA_KPI_033", "Average, Max. Acceleration in Cruise Mode"),
        34: ("SPA_KPI_034", "Average, Max. Deceleration in Cruise Mode"),
        35: ("SPA_KPI_035", "RMS.Max. Positive Jerk in Cruise Mode"),
        36: ("SPA_KPI_036", "Average, Max. Negative Jerk in Cruise Mode"),
        37: ("SPA_KPI_037", "TTC at which ACC reacts to a slower target"),
        38: ("SPA_KPI_038", "Average, Max. Deceleration in Curve Speed Reduction Mode"),
        39: ("SPA_KPI_039", "Average, Max. Negative Jerk in Curve Speed Reduction Mode"),
        40: ("SPA_KPI_040", "Average, Min, Max. Lateral Accelerations in Curve Speed Reduction Mode"),
        41: ("SPA_KPI_041", "Max. Deactivation Jerk"),
        42: ("SPA_KPI_042", "Min. Acc Pedal displacement for ACC override"),
        43: ("SPA_KPI_043", "ACC Timeout period during acc. Pedal override"),
        44: ("SPA_KPI_044", "Time to reach target speed when resuming ACC"),
        45: ("SPA_KPI_045", "Time to recover speed in cut-out scenarios (with no target ahead)")
    },

    # ALCA (LCA_KPI_... naming in your provided list)
    'ALCA': {
        1: ("LCA_KPI_001", "Min. vehicle speed at which ALCA/DILCA is active"),
        2: ("LCA_KPI_002", "Max. vehicle speed at which ALCA/DILCA is active"),
        3: ("LCA_KPI_003", "Min. Lane Width for which ALCA/DILCA is active"),
        4: ("LCA_KPI_004", "Max. Lane Width for which ALCA/DILCA is active"),
        5: ("LCA_KPI_005", "Radius of curvature for which ALCA/DILCA is not available"),
        6: ("LCA_KPI_006", "Max. Lateral Acceleration during Lane Change before crossing lane marking"),
        7: ("LCA_KPI_007", "Max. Lateral Acceleration during Lane Change after crossing lane marking"),
        8: ("LCA_KPI_008", "Max., RMS Lateral Jerk during Lane Change before crossing lane marking"),
        9: ("LCA_KPI_009", "Max., RMS Lateral Jerk during Lane Change after crossing lane marking"),
        10: ("LCA_KPI_010", "Peak Lateral Acceleration during aborted manoeuvre"),
        11: ("LCA_KPI_011", "Peak and RMS Lateral Jerk during aborted manoeuvre"),
        12: ("LCA_KPI_012", "Lane Change Duration"),
        13: ("LCA_KPI_013", "Max. and Min. TTC at which Lane change is cancelled due to critical situation"),
        14: ("LCA_KPI_014", "Time Gap at which a Lane change is resumed after overtaking slower vehicle in adjacent lane"),
        15: ("LCA_KPI_015", "Time Gap at which a Lane change is resumed after being overtaken by faster vehicle in adjacent lane"),
        16: ("LCA_KPI_016", "Duration of various phases of lane change (detailed)"),
        17: ("LCA_KPI_017", "Max. waiting period before lane change is cancelled due to presence of obstruction"),
        18: ("LCA_KPI_018", "Number of Lane Change Manoeuvres Aborted due to critical situations"),
        19: ("LCA_KPI_019", "Number of Lane Change Manoeuvres Aborted due to non-critical conditions"),
        20: ("LCA_KPI_020", "Number of Takeover Requests"),
        21: ("LCA_KPI_021", "False Positives"),
        22: ("LCA_KPI_022", "False Negatives")
    },

    # LKA
    'LKA': {
        1: ("LKA_KPI_001", "Max. Operating Speed for LKA"),
        2: ("LKA_KPI_002", "Min. Operating Speed for LKA"),
        3: ("LKA_KPI_003", "Max. Lane width for which LKA was active"),
        4: ("LKA_KPI_004", "Min. Lane width for which LKA was active"),
        5: ("LKA_KPI_005", "Minimum RoC of Lane for which LKA was activated"),
        6: ("LKA_KPI_006", "Max departure rate for which LKA avoids departure with DTLE ≤ -0.3m"),
        7: ("LKA_KPI_007", "Max. departure rate for which LKA returns the SV to its original lane"),
        8: ("LKA_KPI_008", "Max departure rate for which LKA intervenes"),
        9: ("LKA_KPI_009", "Max. DTLE after which LKA returns the SV to the original lane"),
        10: ("LKA_KPI_010", "Min. DTLE after which LKA returns the SV to the original lane"),
        11: ("LKA_KPI_011", "Max. Lateral Acceleration during LKA intervention"),
        12: ("LKA_KPI_012", "Max. Jerk Rate during LKA intervention"),
        13: ("LKA_KPI_013", "Earliest DTLE at which LKA intervention occurred"),
        14: ("LKA_KPI_014", "Latest DTLE at which LKA intervention occurred"),
        15: ("LKA_KPI_015", "Min Speed at which Hands-off warning is provided"),
        16: ("LKA_KPI_016", "Time interval between hands-off condition and optical warning start"),
        17: ("LKA_KPI_017", "Time interval between hands-off condition and L1 acoustic warning start"),
        18: ("LKA_KPI_018", "Time interval between hands-off condition and L2 acoustic warning start"),
        19: ("LKA_KPI_019", "Duration of Hands-off optical warning"),
        20: ("LKA_KPI_020", "Duration of Hands-off audio warning Level 1"),
        21: ("LKA_KPI_021", "Duration of Hands-off audio warning Level 2"),
        22: ("LKA_KPI_022", "Steering over-ride torque"),
        23: ("LKA_KPI_023", "False Positives/km"),
        24: ("LKA_KPI_024", "False Negatives/km")
    },

    # LDW
    'LDW': {
        1: ("LDW_KPI_001", "Max. Operating Speed for LDW"),
        2: ("LDW_KPI_002", "Min. Operating Speed for LDW"),
        3: ("LDW_KPI_003", "Max. Lane width for which LDW was active"),
        4: ("LDW_KPI_004", "Min. Lane width for which LDW was active"),
        5: ("LDW_KPI_005", "Minimum RoC of Lane for which LDW was activated"),
        6: ("LDW_KPI_006", "Max. Departure rate for which LDW was provided with DTLE ≤ -0.2m"),
        7: ("LDW_KPI_007", "Max. Departure rate at which LDW was activated"),
        8: ("LDW_KPI_008", "LDW activation DTLE zone"),
        9: ("LDW_KPI_009", "Earliest LDW activation DTLE"),
        10: ("LDW_KPI_010", "Latest LDW activation DTLE"),
        11: ("LDW_KPI_011", "Warning duration"),
        12: ("LDW_KPI_012", "False Positives/km"),
        13: ("LDW_KPI_013", "False Negatives/km")
    },

    # TSR
    'TSR': {
        1: ("TSR_KPI_001", "False Positives (Traffic)/km"),
        2: ("TSR_KPI_002", "False Negatives (Traffic)/km"),
        3: ("TSR_KPI_003", "True Positives (Traffic)/km"),
        4: ("TSR_KPI_004", "Max, Min and Avg. Vehicle to Speed-limit sign distance at which Traffic Sign was detected"),
        5: ("TSR_KPI_005", "Max, Min and Avg. Vehicle to Speed-limit sign distance/time after crossing sign at which Traffic Sign was displayed to driver"),
        6: ("TSR_KPI_006", "Max, Min and Avg. Vehicle to Speed-limit sign distance/time after crossing at which warning (if applicable) was provided"),
        7: ("TSR_KPI_007", "Max. Lateral gap between Vehicle and traffic sign at which sign was detected by vehicle"),
        8: ("TSR_KPI_008", "Recognition Accuracy"),
        9: ("TSR_KPI_009", "Contextual correctness (Lane Relevancy, Multi-symbol signs)"),
        10: ("TSR_KPI_010", "Redundancy Consistency Rate"),
        11: ("TSR_KPI_011", "Redundancy Activation Rate"),
        12: ("TSR_KPI_012", "% of time TSR was not able to detect any Speed Limit"),
        13: ("TSR_KPI_013", "Camera-Map Speed Limit Decay Time"),
        14: ("TSR_KPI_014", "Duration for which new traffic sign is displayed on IPC")
    },

    # HBA
    'HBA': {
        1: ("HBA_KPI_001", "Total number of False Positive (unnecessary dimming events without traffic)"),
        2: ("HBA_KPI_002", "Total number of False Negatives (missed detections where dimming should have occurred)"),
        3: ("HBA_KPI_003", "Reaction Time (s)"),
        4: ("HBA_KPI_004", "Manual Override Frequency per 100km"),
        5: ("HBA_KPI_005", "SV max. Operating speed for HBA"),
        6: ("HBA_KPI_006", "SV min. Operating speed for HBA"),
        7: ("HBA_KPI_007", "Max Longitudinal Dipping Distance"),
        8: ("HBA_KPI_008", "Max Lateral Dipping Distance"),
        9: ("HBA_KPI_009", "HBA Reactivation Delay After Target Vehicle Exit zone")
    }
}

# Feature signal list (you can expand later by reading excel or adjusting)
FEATURE_SIGNAL_MAP = {
    'ACC': [
        'SV_Speed_GPS', 'TV_Speed', 'Set_Speed', 'Rel_Speed',
        'Headway', 'Lateral_Dist', 'Timegap', 'TTC',
        'SV_Accel_X', 'Tgt_Accel', 'Jerk_X',
        'Lane_Curvature', 'SV_Accel_Y', 'Jerk_Y',
        'Lane_Offset', 'Yaw_Rate', 'Steering_Angle'
    ],
    'iACC': [
        'SV_Speed_GPS', 'TV_Speed', 'Set_Speed', 'Rel_Speed',
        'Headway', 'Timegap', 'TTC',
        'SV_Accel_X', 'Tgt_Accel', 'Jerk_X',
        'Lane_Offset', 'Lateral_Dist', 'Lane_Curvature',
        'SV_Accel_Y', 'Jerk_Y', 'Steering_Angle', 'Yaw_Rate'
    ],
    'LCF': [
        'Lane_Offset', 'Lane_Width', 'Lane_Curvature',
        'Lane_Marking_Left', 'Lane_Marking_Right',
        'Lateral_Dist', 'SV_Accel_Y', 'Jerk_Y',
        'Steering_Angle', 'Yaw_Rate', 'SV_Speed_GPS'
    ],
    'SPA': [
        'SV_Speed_GPS', 'TV_Speed', 'Set_Speed', 'Headway', 'Timegap',
        'Lane_Offset', 'Lateral_Dist', 'Lane_Curvature',
        'SV_Accel_X', 'SV_Accel_Y', 'Jerk_X', 'Jerk_Y',
        'Steering_Angle', 'Yaw_Rate', 'Tgt_Accel'
    ],
    'ALCA': [
        'Lane_Offset', 'Lateral_Dist', 'Lane_Width',
        'Lane_Marking_Left', 'Lane_Marking_Right',
        'SV_Accel_Y', 'Jerk_Y', 'Steering_Angle',
        'Yaw_Rate', 'SV_Speed_GPS', 'Headway', 'Rel_Speed'
    ],
    'LKA': [
        'Lane_Offset', 'Lateral_Dist', 'Lane_Marking_Left', 'Lane_Marking_Right',
        'Steering_Angle', 'SV_Accel_Y', 'Jerk_Y',
        'Yaw_Rate', 'SV_Speed_GPS', 'Lane_Width'
    ],
    'LDW': [
        'Lane_Offset', 'Lateral_Dist', 'Lane_Marking_Left', 'Lane_Marking_Right',
        'Lane_Width', 'SV_Speed_GPS', 'Yaw_Rate',
        'Steering_Angle'
    ],
    'TSR': [
        'SV_Speed_GPS', 'Set_Speed', 'SV_Accel_X'
    ],
    'HBA': [
        'SV_Speed_GPS', 'Headway', 'TV_Speed'
    ]
}

# convenience helper
def get_kpi_display_list(feature):
    """Return list of 'n: description' for a feature to populate dropdowns."""
    klist = FEATURE_KPI_DEFS.get(feature, {})
    return [f"{k}: {v[1]}" for k, v in sorted(klist.items())]
