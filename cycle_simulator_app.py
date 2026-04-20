import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from streamlit_autorefresh import st_autorefresh

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="Thermodynamic Cycle Simulator", layout="wide")
st.title("Thermodynamic Cycle Simulator (Real-Time )")

# ------------------ SESSION STATE ------------------
if "sim_time" not in st.session_state:
    st.session_state.sim_time = 0

# ------------------ HELPER FUNCTIONS ------------------
def time_variation(base, amp, freq=0.2):
    return base + amp * np.sin(freq * st.session_state.sim_time)

# ------------------ CYCLE FUNCTIONS ------------------
def otto_cycle(cr, t1, p1, gamma):
    v1, v2 = 1, 1 / cr
    t2 = t1 * cr ** (gamma - 1)
    p2 = p1 * cr ** gamma
    t3 = t2 * 1.6
    p3 = p2 * 1.6
    t4 = t3 / cr ** (gamma - 1)
    p4 = p3 / cr ** gamma

    v = [v1, v2, v2, v1, v1]
    p = [p1, p2, p3, p4, p1]
    t = [t1, t2, t3, t4, t1]
    return v, p, t

def efficiency_otto(cr, gamma):
    return 1 - (1 / cr ** (gamma - 1))

def diesel_cycle(cr, rc, t1, p1, gamma):
    v1, v2 = 1, 1 / cr
    v3 = v2 * rc
    t2 = t1 * cr ** (gamma - 1)
    p2 = p1 * cr ** gamma
    t3 = t2 * rc
    p3 = p2
    t4 = t3 / cr ** (gamma - 1)
    p4 = p3 / cr ** gamma

    v = [v1, v2, v3, v1, v1]
    p = [p1, p2, p3, p4, p1]
    t = [t1, t2, t3, t4, t1]
    return v, p, t

def efficiency_diesel(cr, rc, gamma):
    return 1 - (1 / cr ** (gamma - 1)) * ((rc ** gamma - 1) / (gamma * (rc - 1)))

def brayton_cycle(pr, t1, gamma):
    t2 = t1 * pr ** ((gamma - 1) / gamma)
    t3 = t2 * 1.5
    t4 = t3 / pr ** ((gamma - 1) / gamma)

    v = [1, 0.7, 0.7, 1, 1]
    p = [1, pr, pr, 1, 1]
    t = [t1, t2, t3, t4, t1]
    return v, p, t

def efficiency_brayton(pr, gamma):
    return 1 - (1 / pr ** ((gamma - 1) / gamma))

def rankine_cycle(t_high, t_low, p_high, p_low):
    v = [0.001, 0.001, 0.02, 0.02, 0.001]
    p = [p_low, p_high, p_high, p_low, p_low]
    t = [t_low, t_high, t_high - 50, t_low + 20, t_low]
    return v, p, t

def efficiency_rankine(th, tl):
    return 1 - (tl / th)

# ------------------ SIDEBAR ------------------
st.sidebar.title("⚙ Simulation Settings")
cycle_type = st.sidebar.selectbox(
    "Select Cycle",
    ["Otto", "Diesel", "Brayton", "Rankine"]
)

run_sim = st.sidebar.toggle("▶ Start / Pause Simulation")
speed = st.sidebar.slider("Animation Speed (seconds)", 0.5, 2.0, 1.0)

if run_sim:
    st_autorefresh(interval=int(speed * 1000), key="refresh")
    st.session_state.sim_time += 1

st.sidebar.metric("Simulation Time (s)", st.session_state.sim_time)

# ------------------ MAIN DISPLAY ------------------
col1, col2 = st.columns(2)

# ------------------ OTTO ------------------
if cycle_type == "Otto":
    with col1:
        cr = st.slider("Compression Ratio", 5.0, 18.0, 8.0)
        t1 = st.slider("Initial Temperature (K)", 250, 400, 300)
        p1 = st.slider("Initial Pressure (kPa)", 80, 120, 100)
        gamma = st.slider("Gamma (γ)", 1.3, 1.7, 1.4)

    t1 = time_variation(t1, 15) if run_sim else t1
    p1 = time_variation(p1, 10) if run_sim else p1

    v, p, t = otto_cycle(cr, t1, p1, gamma)
    eff = efficiency_otto(cr, gamma)

# ------------------ DIESEL ------------------
elif cycle_type == "Diesel":
    with col1:
        cr = st.slider("Compression Ratio", 12.0, 25.0, 18.0)
        rc = st.slider("Cutoff Ratio", 1.1, 2.5, 1.5)
        t1 = st.slider("Initial Temperature (K)", 250, 400, 300)
        p1 = st.slider("Initial Pressure (kPa)", 80, 120, 100)
        gamma = st.slider("Gamma (γ)", 1.3, 1.7, 1.4)

    t1 = time_variation(t1, 20) if run_sim else t1
    p1 = time_variation(p1, 12) if run_sim else p1

    v, p, t = diesel_cycle(cr, rc, t1, p1, gamma)
    eff = efficiency_diesel(cr, rc, gamma)

# ------------------ BRAYTON ------------------
elif cycle_type == "Brayton":
    with col1:
        pr = st.slider("Pressure Ratio", 2.0, 30.0, 10.0)
        t1 = st.slider("Inlet Temperature (K)", 250, 400, 300)
        gamma = st.slider("Gamma (γ)", 1.3, 1.7, 1.4)

    t1 = time_variation(t1, 25) if run_sim else t1

    v, p, t = brayton_cycle(pr, t1, gamma)
    eff = efficiency_brayton(pr, gamma)

# ------------------ RANKINE ------------------
else:
    with col1:
        t_high = st.slider("Boiler Temperature (K)", 400, 1000, 600)
        t_low = st.slider("Condenser Temperature (K)", 250, 400, 300)
        p_high = st.slider("Boiler Pressure (kPa)", 1000, 20000, 15000)
        p_low = st.slider("Condenser Pressure (kPa)", 5, 50, 10)

    t_high = time_variation(t_high, 30) if run_sim else t_high
    t_low = time_variation(t_low, 10) if run_sim else t_low

    v, p, t = rankine_cycle(t_high, t_low, p_high, p_low)
    eff = efficiency_rankine(t_high, t_low)

# ------------------ PLOTS ------------------
with col2:
    st.metric("Thermal Efficiency", f"{eff*100:.2f}%")

    fig1, ax1 = plt.subplots()
    ax1.plot(v, p, marker='o')
    ax1.set_xlabel("Volume")
    ax1.set_ylabel("Pressure")
    ax1.set_title(f"{cycle_type} Cycle - PV Diagram")
    st.pyplot(fig1)

    fig2, ax2 = plt.subplots()
    ax2.plot(range(len(t)), t, marker='o')
    ax2.set_xlabel("Process")
    ax2.set_ylabel("Temperature")
    ax2.set_title(f"{cycle_type} Cycle - TS Representation")
    st.pyplot(fig2)