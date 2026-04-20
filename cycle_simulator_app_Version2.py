import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- Helper functions for cycles ---
def otto_cycle(compression_ratio, t1, p1, gamma=1.4):
    # Simple ideal Otto cycle calculations
    r = compression_ratio
    t2 = t1 * r**(gamma-1)
    t3 = t2 * 2  # Assume heat addition doubles T
    t4 = t3 / r**(gamma-1)
    p2 = p1 * r**gamma
    p3 = p2 * (t3/t2)
    p4 = p3 / r**gamma

    # PV points for plotting
    v1 = 1
    v2 = v1 / r
    v = [v1, v2, v2, v1, v1]
    p = [p1, p2, p3, p4, p1]
    t = [t1, t2, t3, t4, t1]
    return v, p, t

def efficiency_otto(r, gamma=1.4):
    return 1 - 1/(r**(gamma-1))

# Placeholder functions for other cycles (to expand!)
def diesel_cycle(compression_ratio, cutoff_ratio, t1, p1, gamma=1.4):
    # Simplified Diesel cycle
    r = compression_ratio
    rc = cutoff_ratio
    t2 = t1 * r**(gamma-1)
    t3 = t2 * rc
    t4 = t3 / (rc * r**(gamma-1))
    p2 = p1 * r**gamma
    p3 = p2 * rc
    p4 = p3 / (rc * r**gamma)
    v1 = 1
    v2 = v1 / r
    v3 = v2 * rc
    v4 = v1
    v = [v1, v2, v3, v4, v1]
    p = [p1, p2, p3, p4, p1]
    t = [t1, t2, t3, t4, t1]
    return v, p, t

def efficiency_diesel(r, rc, gamma=1.4):
    return 1 - (1 / (r**(gamma-1))) * ((rc**gamma - 1) / (gamma * (rc - 1)))

def brayton_cycle(pressure_ratio, t1, gamma=1.4):
    # Simplified Brayton cycle
    rp = pressure_ratio
    t2 = t1 * rp**((gamma-1)/gamma)
    t3 = t2 * 2  # Assume heat addition doubles T
    t4 = t1 * ((t3/t2) / rp**((gamma-1)/gamma))
    p1 = 100
    p2 = p1 * rp
    p3 = p2
    p4 = p1
    v = [1, 1, 2, 2, 1]
    p = [p1, p2, p3, p4, p1]
    t = [t1, t2, t3, t4, t1]
    return v, p, t

def efficiency_brayton(rp, gamma=1.4):
    return 1 - 1/(rp**((gamma-1)/gamma))

def rankine_cycle(t_high, t_low, p_high, p_low):
    # Placeholder Rankine cycle
    v = [1, 0.5, 0.5, 1, 1]
    p = [p_high, p_high, p_low, p_low, p_high]
    t = [t_high, t_high, t_low, t_low, t_high]
    return v, p, t

def efficiency_rankine(t_high, t_low):
    return 1 - (t_low / t_high)

# --- Streamlit UI ---
st.set_page_config(page_title="Cycle Simulator – Build Your Own Engine", layout="centered")
st.title("Cycle Simulator – Build Your Own Engine")
st.markdown("""
Design thermodynamic engine cycles!  
Select a cycle, tune parameters, and try to beat real-world engine efficiencies.
""")

# Cycle selection
cycle_type = st.selectbox("Cycle Type", ["Otto", "Diesel", "Rankine", "Brayton"])

if cycle_type == "Otto":
    st.subheader("Otto Cycle Parameters")
    cr = st.slider("Compression Ratio", 5.0, 18.0, 8.0)
    t1 = st.slider("Initial Temperature (K)", 250, 400, 300)
    p1 = st.slider("Initial Pressure (kPa)", 80, 120, 100)
    gamma = st.slider("Specific Heat Ratio (γ)", 1.3, 1.7, 1.4)

    v, p, t = otto_cycle(cr, t1, p1, gamma)
    eff = efficiency_otto(cr, gamma)
    work = (p[2]-p[0]) * (v[0]-v[1])  # Simplified

    st.metric("Thermal Efficiency", f"{eff*100:.1f}%")
    st.metric("Work Output (arbitrary units)", f"{work:.2f}")

    # PV Diagram
    fig, ax = plt.subplots()
    ax.plot(v, p, marker='o')
    ax.set_xlabel("Volume")
    ax.set_ylabel("Pressure")
    ax.set_title("Otto Cycle PV Diagram")
    st.pyplot(fig)

    # TS Diagram (simplified)
    fig2, ax2 = plt.subplots()
    ax2.plot([0,1,2,3,4], t, marker='o')
    ax2.set_xlabel("Entropy (arbitrary)")
    ax2.set_ylabel("Temperature (K)")
    ax2.set_title("Otto Cycle TS Diagram")
    st.pyplot(fig2)

    # Gamification
    real_world_eff = 0.35
    st.info(f"Real-world Otto engine efficiency: {real_world_eff*100:.1f}%")
    if eff > real_world_eff:
        st.success("You beat the real-world engine! 🚗🔥")
    else:
        st.warning("Can you tweak parameters to beat a real engine?")

elif cycle_type == "Diesel":
    st.subheader("Diesel Cycle Parameters")
    cr = st.slider("Compression Ratio", 12.0, 25.0, 18.0)
    rc = st.slider("Cutoff Ratio", 1.1, 2.5, 1.5)
    t1 = st.slider("Initial Temperature (K)", 250, 400, 300, key="t1_diesel")
    p1 = st.slider("Initial Pressure (kPa)", 80, 120, 100, key="p1_diesel")
    gamma = st.slider("Specific Heat Ratio (γ)", 1.3, 1.7, 1.4, key="gamma_diesel")

    v, p, t = diesel_cycle(cr, rc, t1, p1, gamma)
    eff = efficiency_diesel(cr, rc, gamma)
    work = (p[2]-p[0]) * (v[0]-v[1])  # Simplified

    st.metric("Thermal Efficiency", f"{eff*100:.1f}%")
    st.metric("Work Output (arbitrary units)", f"{work:.2f}")

    fig, ax = plt.subplots()
    ax.plot(v, p, marker='o')
    ax.set_xlabel("Volume")
    ax.set_ylabel("Pressure")
    ax.set_title("Diesel Cycle PV Diagram")
    st.pyplot(fig)

    fig2, ax2 = plt.subplots()
    ax2.plot([0,1,2,3,4], t, marker='o')
    ax2.set_xlabel("Entropy (arbitrary)")
    ax2.set_ylabel("Temperature (K)")
    ax2.set_title("Diesel Cycle TS Diagram")
    st.pyplot(fig2)

    real_world_eff = 0.40
    st.info(f"Real-world Diesel engine efficiency: {real_world_eff*100:.1f}%")
    if eff > real_world_eff:
        st.success("You beat the real-world diesel engine! 🚚🔥")
    else:
        st.warning("Try to beat a real diesel engine!")

elif cycle_type == "Brayton":
    st.subheader("Brayton Cycle Parameters")
    pr = st.slider("Pressure Ratio", 2.0, 30.0, 10.0)
    t1 = st.slider("Inlet Temperature (K)", 250, 400, 300, key="t1_brayton")
    gamma = st.slider("Specific Heat Ratio (γ)", 1.3, 1.7, 1.4, key="gamma_brayton")

    v, p, t = brayton_cycle(pr, t1, gamma)
    eff = efficiency_brayton(pr, gamma)
    work = (p[2]-p[0]) * (v[2]-v[1])  # Simplified

    st.metric("Thermal Efficiency", f"{eff*100:.1f}%")
    st.metric("Work Output (arbitrary units)", f"{work:.2f}")

    fig, ax = plt.subplots()
    ax.plot(v, p, marker='o')
    ax.set_xlabel("Volume (arbitrary)")
    ax.set_ylabel("Pressure")
    ax.set_title("Brayton Cycle PV Diagram")
    st.pyplot(fig)

    fig2, ax2 = plt.subplots()
    ax2.plot([0,1,2,3,4], t, marker='o')
    ax2.set_xlabel("Entropy (arbitrary)")
    ax2.set_ylabel("Temperature (K)")
    ax2.set_title("Brayton Cycle TS Diagram")
    st.pyplot(fig2)

    real_world_eff = 0.45
    st.info(f"Real-world jet engine efficiency: {real_world_eff*100:.1f}%")
    if eff > real_world_eff:
        st.success("You beat a jet engine! ✈️🔥")
    else:
        st.warning("Try to beat a jet engine!")

elif cycle_type == "Rankine":
    st.subheader("Rankine Cycle Parameters")
    t_high = st.slider("Boiler Temperature (K)", 400, 1000, 600)
    t_low = st.slider("Condenser Temperature (K)", 250, 400, 300, key="t_low_rankine")
    p_high = st.slider("Boiler Pressure (kPa)", 1000, 20000, 15000)
    p_low = st.slider("Condenser Pressure (kPa)", 5, 50, 10)

    v, p, t = rankine_cycle(t_high, t_low, p_high, p_low)
    eff = efficiency_rankine(t_high, t_low)
    work = (p[0]-p[-1]) * (v[0]-v[1])  # Simplified

    st.metric("Thermal Efficiency", f"{eff*100:.1f}%")
    st.metric("Work Output (arbitrary units)", f"{work:.2f}")

    fig, ax = plt.subplots()
    ax.plot(v, p, marker='o')
    ax.set_xlabel("Volume (arbitrary)")
    ax.set_ylabel("Pressure (kPa)")
    ax.set_title("Rankine Cycle PV Diagram")
    st.pyplot(fig)

    fig2, ax2 = plt.subplots()
    ax2.plot([0,1,2,3,4], t, marker='o')
    ax2.set_xlabel("Entropy (arbitrary)")
    ax2.set_ylabel("Temperature (K)")
    ax2.set_title("Rankine Cycle TS Diagram")
    st.pyplot(fig2)

    real_world_eff = 0.42
    st.info(f"Modern steam power plant efficiency: {real_world_eff*100:.1f}%")
    if eff > real_world_eff:
        st.success("You beat a modern steam plant! ⚡🔥")
    else:
        st.warning("Try to beat a real Rankine cycle plant!")

st.markdown("---")
st.caption("Built with Python, NumPy, Matplotlib, and Streamlit.")
