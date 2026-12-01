
import streamlit as st
import numpy as np
import tifffile
import tempfile
import subprocess
import sys
from pathlib import Path
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="QPI Studio | Phase Imaging",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# FLOATING GLASS UI
# --------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

.stApp {
    background:
      radial-gradient(circle at 10% 5%, rgba(103,80,220,.25), transparent 28%),
      radial-gradient(circle at 90% 20%, rgba(32,173,190,.16), transparent 25%),
      linear-gradient(135deg, #080d1b 0%, #11152b 55%, #0b1222 100%);
    color: #edf0ff;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: rgba(12, 17, 36, .88);
    border-right: 1px solid rgba(255,255,255,.09);
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #f4f5ff !important;
}

.hero {
    padding: 28px 30px;
    border-radius: 24px;
    background: linear-gradient(120deg, rgba(105,83,220,.25), rgba(34,177,190,.12));
    border: 1px solid rgba(255,255,255,.15);
    box-shadow: 0 18px 50px rgba(0,0,0,.22);
    margin-bottom: 24px;
}

.hero-tag {
    color: #9fdde8;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero h1 {
    font-size: 36px;
    margin: 8px 0;
}

.hero p {
    color: #b8c1dc;
    margin-bottom: 0;
}

.glass {
    background: rgba(255,255,255,.055);
    border: 1px solid rgba(255,255,255,.11);
    border-radius: 20px;
    padding: 20px;
    box-shadow: 0 12px 35px rgba(0,0,0,.16);
    backdrop-filter: blur(16px);
}

.metric {
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.12);
    border-radius: 17px;
    padding: 17px 19px;
}

.metric-label {
    color: #9ca9ca;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: #ffffff;
    font-size: 25px;
    font-weight: 700;
    margin-top: 6px;
}

.small-muted {
    color: #aab5d0;
    font-size: 13px;
}

div.stButton > button,
div.stDownloadButton > button {
    border: 0;
    border-radius: 12px;
    padding: 10px 20px;
    color: white;
    font-weight: 700;
    background: linear-gradient(100deg, #7457e8, #287fbd);
    transition: .2s ease;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(105,83,220,.3);
    color: white;
}

[data-testid="stFileUploader"] {
    background: rgba(255,255,255,.035);
    border: 1px dashed rgba(160,170,220,.45);
    border-radius: 16px;
    padding: 12px;
}

hr {
    border-color: rgba(255,255,255,.12);
}

.stTabs [data-baseweb="tab"] {
    color: #cbd3ec;
}

.stTabs [aria-selected="true"] {
    color: #a99aff !important;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HELPERS
# --------------------------------------------------
def card_metric(label, value):
    st.markdown(
        f"""
        <div class="metric">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def read_tiff(path):
    try:
        return tifffile.imread(path)
    except Exception:
        return None

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
with st.sidebar:
    st.markdown("## QPI Studio")
    st.caption("Quantitative Phase Imaging")
    st.markdown("---")

    page = st.radio(
        "WORKSPACE",
        ["Overview", "Reconstruction", "Results & Analysis", "About"],
        label_visibility="visible"
    )

    st.markdown("---")
    st.markdown("### Reconstruction engine")
    st.markdown("**TIE + TV Regularization**")
    st.caption("Transport of Intensity Equation")
    st.caption("Weighted phase reconstruction")

    st.markdown("---")
    st.caption("QPI Studio · Research Interface")

# --------------------------------------------------
# HERO
# --------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-tag">COMPUTATIONAL MICROSCOPY</div>
    <h1>Quantitative Phase Imaging</h1>
    <p>
        A computational workspace for phase reconstruction,
        visualization and quantitative analysis of microscopy data.
    </p>
</div>
""", unsafe_allow_html=True)
# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------
if page == "Overview":
    st.subheader("Your imaging workspace")

    c1, c2, c3 = st.columns(3)
    with c1:
        card_metric("Reconstruction method", "TIE + TV")
    with c2:
        card_metric("Input format", "TIFF stack")
    with c3:
        card_metric("Minimum Z-planes", "3")

    st.write("")
    left, right = st.columns([1.35, 1])

    with left:
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown("###  What you can do")
        st.markdown("""
        - Upload brightfield TIFF Z-stacks
        - Configure optical and reconstruction parameters
        - Run phase reconstruction using the existing algorithm
        - Preview reconstructed phase maps
        - Download generated TIFF outputs
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown("### ⚙️ Workflow")
        st.markdown("""
        **01 — Upload**

        Select sequential TIFF images.

        **02 — Configure**

        Set Z-planes, Z-step and wavelength.

        **03 — Reconstruct**

        Run the TIE + TV pipeline.

        **04 — Analyze**

        Inspect and download phase maps.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# RECONSTRUCTION
# --------------------------------------------------
elif page == "Reconstruction":
    st.subheader(" Phase reconstruction")
    st.caption("Upload a complete, sequential TIFF Z-stack and configure the reconstruction.")

    uploaded_files = st.file_uploader(
        "Upload TIFF images",
        type=["tif", "tiff"],
        accept_multiple_files=True,
        help="Select all planes belonging to the stack. Files are sorted by filename."
    )

    if uploaded_files:
        uploaded_files = sorted(uploaded_files, key=lambda f: f.name.lower())

        c1, c2, c3 = st.columns(3)
        with c1:
            card_metric("Uploaded images", len(uploaded_files))
        with c2:
            card_metric("File format", "TIFF")
        with c3:
            card_metric("Stack status", "Check settings")

        with st.expander("View uploaded files"):
            for file in uploaded_files:
                st.write("•", file.name)

        st.markdown("### Reconstruction settings")
        a, b = st.columns(2)

        with a:
            z_planes = st.number_input(
                "Number of Z-planes per stack",
                min_value=3, max_value=101, value=5, step=2
            )
            z_step = st.number_input(
                "Z-step (µm)",
                min_value=0.001, max_value=100.0,
                value=0.25, step=0.05, format="%.3f"
            )
            wavelength_nm = st.number_input(
                "Illumination wavelength (nm)",
                min_value=100.0, max_value=2000.0,
                value=512.0, step=1.0
            )

        with b:
            iterations = st.number_input(
                "TV iterations",
                min_value=1, max_value=5000, value=250, step=50
            )
            output_name = st.text_input(
                "Output folder name", value="qpi_results"
            )
            st.info(
                "Use the actual acquisition Z-step and wavelength for your microscope."
            )

        if len(uploaded_files) < z_planes:
            st.warning("You have fewer uploaded files than the selected Z-plane count.")
        elif len(uploaded_files) % z_planes != 0:
            st.warning(
                "The file count is not divisible by the Z-plane count. "
                "The algorithm may ignore an incomplete final stack."
            )

        run_button = st.button(
            " Run phase reconstruction",
            use_container_width=True,
            disabled=len(uploaded_files) < z_planes
        )

        if run_button:
            project_dir = Path(__file__).resolve().parent
            algorithm = project_dir / "main_flexible.py"

            if not algorithm.exists():
                st.error("main_flexible.py was not found beside app.py.")
            else:
                with tempfile.TemporaryDirectory() as temp:
                    temp_path = Path(temp)
                    input_dir = temp_path / "input"
                    output_dir = temp_path / output_name
                    input_dir.mkdir()

                    for index, file in enumerate(uploaded_files):
                        safe_name = Path(file.name).name
                        (input_dir / safe_name).write_bytes(file.getvalue())

                    command = [
                        sys.executable,
                        str(algorithm),
                        "--input-dir", str(input_dir),
                        "--output-dir", str(output_dir),
                        "--z-planes", str(int(z_planes)),
                        "--z-step", str(float(z_step)),
                        "--wavelength", str(float(wavelength_nm) * 1e-9),
                        "--iterations", str(int(iterations))
                    ]

                    st.markdown("### Processing")
                    progress = st.progress(10)
                    status = st.empty()
                    status.info("Starting the TIE + TV reconstruction pipeline...")

                    try:
                        progress.progress(30)
                        result = subprocess.run(
                            command,
                            cwd=str(project_dir),
                            capture_output=True,
                            text=True,
                            timeout=1800
                        )
                        progress.progress(100)

                        if result.returncode != 0:
                            status.error("Reconstruction failed.")
                            st.error("The algorithm returned an error.")
                            st.code(result.stderr or result.stdout)
                        else:
                            status.success("Reconstruction process completed.")

                            if output_dir.exists():
                                output_files = sorted(
                                    list(output_dir.glob("*.tif")) +
                                    list(output_dir.glob("*.tiff"))
                                )

                                if output_files:
                                    st.session_state["qpi_outputs"] = [
                                        (p.name, p.read_bytes())
                                        for p in output_files
                                    ]
                                    st.success(
                                        f"Generated {len(output_files)} phase image(s)."
                                    )
                                    for name, data in st.session_state["qpi_outputs"]:
                                        st.download_button(
                                            f"⬇️ Download {name}",
                                            data=data,
                                            file_name=name,
                                            mime="image/tiff",
                                            key=f"download_{name}"
                                        )
                                else:
                                    st.warning(
                                        "The process finished, but no TIFF output "
                                        "was found in the expected output folder."
                                    )
                            else:
                                st.warning(
                                    "The output folder was not created. "
                                    "Check the algorithm's output path."
                                )

                            if result.stdout:
                                with st.expander("Processing log"):
                                    st.code(result.stdout)

                    except subprocess.TimeoutExpired:
                        status.error("Processing timed out after 30 minutes.")
                    except Exception as error:
                        status.error(f"Could not run reconstruction: {error}")

    else:
        st.markdown("""
        <div class="glass">
          <h3>📂 Start with your TIFF stack</h3>
          <p class="small-muted">
          Upload sequential brightfield images to configure and run phase reconstruction.
          </p>
        </div>
        """, unsafe_allow_html=True)

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

elif page == "Results & Analysis":
    st.subheader("📊 Reconstruction Results")

    outputs = st.session_state.get("qpi_outputs", [])

    if outputs:
        selected = st.selectbox(
            "Select reconstructed phase image",
            range(len(outputs)),
            format_func=lambda i: outputs[i][0]
        )

        name, data = outputs[selected]

        try:
            with tempfile.NamedTemporaryFile(suffix=".tif") as temp_file:
                temp_file.write(data)
                temp_file.flush()
                image = tifffile.imread(temp_file.name)

            array = np.asarray(image)
            array = np.squeeze(array)

            if array.ndim == 3 and array.shape[-1] not in (3, 4):
                array = array[0]

            if array.ndim not in (2, 3):
                st.error(f"Unsupported image dimensions: {array.shape}")

            else:
                display_array = np.nan_to_num(
                    array.astype(np.float32)
                )

                low = np.min(display_array)
                high = np.max(display_array)

                if high > low:
                    display_array = (
                        (display_array - low) / (high - low)
                    )
                else:
                    display_array = np.zeros_like(display_array)

                st.markdown(f"**Selected output:** `{name}`")

                st.image(
    display_array,
    caption="Reconstructed Phase Map",
    use_container_width=True,
    clamp=True
)

                array = np.asarray(array, dtype=np.float64)

                c1, c2, c3 = st.columns(3)

                with c1:
                    card_metric(
                        "Image Dimensions",
                        f"{array.shape[-1]} × {array.shape[-2]}"
                    )

                with c2:
                    card_metric(
                        "Minimum Pixel Value",
                        f"{np.nanmin(array):.3f}"
                    )

                with c3:
                    card_metric(
                        "Maximum Pixel Value",
                        f"{np.nanmax(array):.3f}"
                    )

                if array.ndim == 2:
                    fig = px.imshow(
                        array,
                        color_continuous_scale="Viridis",
                        title="Phase Map Intensity Distribution"
                    )

                    fig.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )

                    st.plotly_chart(fig, use_container_width=True)

        except Exception as error:
            st.error(f"Unable to display TIFF image: {error}")

    else:
        st.info(
            "No reconstruction outputs are available in this session. "
            "Run a reconstruction first."
        )

# --------------------------------------------------
# ABOUT
# --------------------------------------------------
elif page == "About":
    st.subheader("About QPI Studio")

    st.markdown("""
    <div class="glass">
      <h3>Quantitative Phase Imaging using TIE</h3>
      <p>
      This interface provides a workspace for phase reconstruction from
      brightfield microscopy images using the Transport of Intensity Equation.
      </p>
      <hr>
      <b>Core method</b>
      <p class="small-muted">
      Weighted TIE reconstruction with Total Variation regularization.
      </p>
      <b>Core components</b>
      <ul>
        <li>main_flexible.py — reconstruction workflow</li>
        <li>genFourierWeights.py — Fourier-domain weighting</li>
        <li>tieOtf.py — optical transfer functions</li>
        <li>reconPhaseTieTvWeighted.py — phase reconstruction</li>
      </ul>
      <p class="small-muted">
      Research interface. Reconstruction quality depends on acquisition
      settings, stack ordering and optical calibration.
      </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#7f8ba9;font-size:12px;'>"
    "QPI STUDIO · TIE + TV · COMPUTATIONAL MICROSCOPY</p>",
    unsafe_allow_html=True
)
 
