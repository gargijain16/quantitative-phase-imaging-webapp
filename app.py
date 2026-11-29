
import streamlit as st
import os
import sys
import tempfile
import subprocess
import tifffile
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Quantitative Phase Imaging",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 Quantitative Phase Imaging")
st.caption("Transport of Intensity Equation based phase reconstruction")

st.sidebar.header("Reconstruction Settings")

z_planes = st.sidebar.number_input(
    "Number of Z-planes",
    min_value=3,
    value=5,
    step=2
)

z_step = st.sidebar.number_input(
    "Z-step (µm)",
    min_value=0.01,
    value=0.25
)

iterations = st.sidebar.number_input(
    "TV iterations",
    min_value=10,
    value=250
)

st.subheader("Upload Microscopy Images")

files = st.file_uploader(
    "Upload your TIFF Z-stack in focus order",
    type=["tif", "tiff"],
    accept_multiple_files=True
)

if files:
    st.write(f"Uploaded {len(files)} images")

    for f in files:
        st.write(f.name)

if st.button("Run Phase Reconstruction"):
    if not files:
        st.error("Please upload TIFF images.")
    elif len(files) != z_planes:
        st.error(f"Please upload exactly {z_planes} images.")
    else:
        with tempfile.TemporaryDirectory() as temp:
            input_dir = os.path.join(temp, "input")
            output_dir = os.path.join(temp, "output")

            os.makedirs(input_dir)
            os.makedirs(output_dir)

            for i, file in enumerate(files):
                path = os.path.join(
                    input_dir,
                    f"img_{i:03d}.tif"
                )

                with open(path, "wb") as f:
                    f.write(file.getvalue())

            command = [
                sys.executable,
                "main_flexible.py",
                "-i", input_dir,
                "-o", output_dir,
                "-z", str(z_planes),
                "-s", str(z_step),
                "--channel-filter", "",
                "--iterations", str(iterations)
            ]

            with st.spinner("Reconstructing phase images..."):
                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    timeout=600
                )

            if result.returncode != 0:
                st.error("Reconstruction failed")
                st.code(result.stderr or result.stdout)

            else:
                outputs = [
                    f for f in os.listdir(output_dir)
                    if f.lower().endswith((".tif", ".tiff"))
                ]

                if not outputs:
                    st.warning("No output TIFF files were generated.")
                else:
                    st.success("Reconstruction completed!")

                    for name in outputs:
                        result_path = os.path.join(
                            output_dir, name
                        )

                        image = tifffile.imread(result_path)

                        st.subheader(name)

                        fig, ax = plt.subplots()
                        ax.imshow(image, cmap="gray")
                        ax.axis("off")
                        st.pyplot(fig)
                        plt.close(fig)

                        with open(result_path, "rb") as f:
                            st.download_button(
                                "Download reconstructed TIFF",
                                f.read(),
                                file_name=name,
                                key=name
                            )
