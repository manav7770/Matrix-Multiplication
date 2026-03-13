from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import List


def _mat_mul(left: List[List[float]], right: List[List[float]]) -> List[List[float]]:
    rows = len(left)
    cols = len(right[0])
    n = len(right)
    out = [[0.0 for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            out[r][c] = sum(left[r][i] * right[i][c] for i in range(n))
    return out


def _embed_to_2x2(matrix: List[List[float]], dimension: int) -> List[List[float]]:
    """Embed a 1x1 or 3x3 matrix into 2x2 for the 2D visualization."""
    if dimension == 2:
        return matrix
    if dimension == 1:
        return [[matrix[0][0], 0.0], [0.0, 1.0]]
    # 3x3 -> take top-left 2x2 block
    return [[matrix[0][0], matrix[0][1]], [matrix[1][0], matrix[1][1]]]


def _fmt_row(row: List[float]) -> str:
    return "  ".join(f"{v: .2f}" for v in row)


def _scene_code(
    matrix_a: List[List[float]],
    matrix_b: List[List[float]],
    composed: List[List[float]],
    dimension: int,
) -> str:
    """
    Generate a Manim scene that matches the 3Blue1Brown linear algebra aesthetic:
    - Black background
    - Cyan NumberPlane grid
    - White coordinate axes
    - Green / yellow-green i-hat arrow pointing right
    - Red j-hat arrow pointing up
    - Italic hat-notation labels
    - Smooth animated transformation: Identity -> A -> B*A
    """

    a_json = json.dumps(matrix_a)
    b_json = json.dumps(matrix_b)
    c_json = json.dumps(composed)

    # Build matrix display strings for overlay text
    def _mat_str(m):
        rows = []
        for row in m:
            rows.append("[ " + "  ".join(f"{v: .2f}" for v in row) + " ]")
        return "\n".join(rows)

    a_str = _mat_str(matrix_a)
    b_str = _mat_str(matrix_b)
    c_str = _mat_str(composed)

    # Use plain string concatenation to avoid f-string escaping nightmares
    code = (
        'from manimlib import *\n'
        'import numpy as np\n'
        '\n'
        f'A = {a_json}\n'
        f'B = {b_json}\n'
        f'C = {c_json}\n'
        '\n'
        f'A_TEXT = """A:\n{a_str}"""\n'
        f'B_TEXT = """B:\n{b_str}"""\n'
        f'C_TEXT = """B x A:\n{c_str}"""\n'
        '\n'
        '\n'
        'class MatrixTransformPreview(Scene):\n'
        '    def construct(self):\n'
        '        # Black background\n'
        '        self.camera.background_rgba = [0, 0, 0, 1]\n'
        '\n'
        '        # Cyan NumberPlane grid\n'
        '        plane = NumberPlane(\n'
        '            x_range=(-10, 10, 1),\n'
        '            y_range=(-6, 6, 1),\n'
        '            background_line_style=dict(\n'
        '                stroke_color=BLUE,\n'
        '                stroke_width=2,\n'
        '                stroke_opacity=0.65,\n'
        '            ),\n'
        '            faded_line_style=dict(\n'
        '                stroke_color=BLUE,\n'
        '                stroke_width=1,\n'
        '                stroke_opacity=0.12,\n'
        '            ),\n'
        '            faded_line_ratio=4,\n'
        '        )\n'
        '        plane.axes.set_stroke(WHITE, width=2.5, opacity=0.85)\n'
        '\n'
        '        # Ghost grid that stays fixed\n'
        '        bg_plane = plane.copy()\n'
        '        bg_plane.set_stroke(opacity=0.12)\n'
        '\n'
        '        # Basis vectors\n'
        '        i_hat = Arrow(ORIGIN, RIGHT, buff=0, color="#ADFF2F", stroke_width=6)\n'
        '        j_hat = Arrow(ORIGIN, UP,    buff=0, color="#FF6B6B", stroke_width=6)\n'
        '\n'
        '        # Labels\n'
        '        i_label = Text("\\u00ee", font_size=30, slant="italic").set_color("#ADFF2F")\n'
        '        j_label = Text("\\u0135", font_size=30, slant="italic").set_color("#FF6B6B")\n'
        '\n'
        '        i_label.add_updater(lambda m: m.next_to(i_hat.get_end(), UR, buff=0.12))\n'
        '        j_label.add_updater(lambda m: m.next_to(j_hat.get_end(), UL, buff=0.12))\n'
        '\n'
        '        # Diagonal guide line\n'
        '        det_line = Line(9 * DL, 9 * UR, stroke_color=WHITE, stroke_width=1.2, stroke_opacity=0.3)\n'
        '\n'
        '        # Matrix info overlays\n'
        '        info_a = Text(A_TEXT, font_size=20, font="Menlo")\n'
        '        info_a.set_color(GREY_A).fix_in_frame().set_backstroke(width=4)\n'
        '        info_a.to_corner(UL, buff=0.4)\n'
        '\n'
        '        info_b = Text(B_TEXT, font_size=20, font="Menlo")\n'
        '        info_b.set_color(GREY_A).fix_in_frame().set_backstroke(width=4)\n'
        '        info_b.next_to(info_a, DOWN, aligned_edge=LEFT, buff=0.25)\n'
        '\n'
        '        info_c = Text(C_TEXT, font_size=20, font="Menlo")\n'
        '        info_c.set_color(GREY_A).fix_in_frame().set_backstroke(width=4)\n'
        '        info_c.next_to(info_b, DOWN, aligned_edge=LEFT, buff=0.25)\n'
        '\n'
        '        # Assemble scene\n'
        '        self.add(bg_plane, det_line)\n'
        '        self.play(ShowCreation(plane), run_time=1.0)\n'
        '        self.add(i_hat, j_hat, i_label, j_label)\n'
        '        self.wait(0.3)\n'
        '\n'
        '        # Phase 1: apply matrix A\n'
        '        self.play(FadeIn(info_a), run_time=0.35)\n'
        '        plane.prepare_for_nonlinear_transform()\n'
        '        self.play(\n'
        '            plane.animate.apply_matrix(A),\n'
        '            i_hat.animate.apply_matrix(A),\n'
        '            j_hat.animate.apply_matrix(A),\n'
        '            run_time=2.5,\n'
        '            rate_func=smooth,\n'
        '        )\n'
        '        self.wait(0.4)\n'
        '\n'
        '        # Phase 2: apply matrix B\n'
        '        self.play(FadeIn(info_b), run_time=0.35)\n'
        '        self.play(\n'
        '            plane.animate.apply_matrix(B),\n'
        '            i_hat.animate.apply_matrix(B),\n'
        '            j_hat.animate.apply_matrix(B),\n'
        '            run_time=2.5,\n'
        '            rate_func=smooth,\n'
        '        )\n'
        '        self.wait(0.3)\n'
        '\n'
        '        # Show composed result\n'
        '        self.play(FadeIn(info_c), run_time=0.4)\n'
        '        self.wait(1.0)\n'
    )
    return code


def render_manim_preview(
    workspace_root: Path,
    matrix_a: List[List[float]],
    matrix_b: List[List[float]],
    dimension: int,
) -> tuple[str, str]:
    """
    Render the matrix transformation scene with Manim and return
    (relative_media_path, media_type).
    """
    if dimension not in (1, 2, 3):
        raise ValueError("dimension must be 1, 2, or 3")
    if len(matrix_a) != dimension or any(len(r) != dimension for r in matrix_a):
        raise ValueError("matrix A shape does not match dimension")
    if len(matrix_b) != dimension or any(len(r) != dimension for r in matrix_b):
        raise ValueError("matrix B shape does not match dimension")

    # Normalise everything to 2x2 for the 2D scene
    a2 = _embed_to_2x2(matrix_a, dimension)
    b2 = _embed_to_2x2(matrix_b, dimension)
    c2 = _mat_mul(b2, a2)

    manim_root = workspace_root / "manim-master"
    if not manim_root.exists():
        raise FileNotFoundError("manim-master folder not found in workspace root")

    tmp_scene = workspace_root / "generated_manim_scene.py"
    renders_dir = workspace_root / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)

    tmp_scene.write_text(
        _scene_code(a2, b2, c2, dimension), encoding="utf-8"
    )

    base_cmd = [
        sys.executable,
        "-m",
        "manimlib",
        str(tmp_scene),
        "MatrixTransformPreview",
        "-w",
        "-q",
        "-l",
        "-c", "#000000",
        "--file_name", "matrix_preview",
        "--video_dir", str(renders_dir),
    ]

    env = {**__import__("os").environ, "PYTHONPATH": str(manim_root)}

    proc = subprocess.run(
        base_cmd,
        cwd=str(manim_root),
        capture_output=True,
        text=True,
        timeout=120,
        env=env,
    )

    media_type = "video"

    if proc.returncode != 0:
        ffmpeg_missing = "No such file or directory: 'ffmpeg'" in (proc.stderr or "")
        if not ffmpeg_missing:
            raise RuntimeError(
                "Manim rendering failed.\n"
                f"stdout:\n{proc.stdout[-4000:]}\n\n"
                f"stderr:\n{proc.stderr[-4000:]}"
            )

        # Fallback: render last frame as image
        image_cmd = base_cmd + ["-s"]
        proc = subprocess.run(
            image_cmd,
            cwd=str(manim_root),
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                "Manim rendering failed (image fallback).\n"
                f"stdout:\n{proc.stdout[-4000:]}\n\n"
                f"stderr:\n{proc.stderr[-4000:]}"
            )
        media_type = "image"

    outputs = sorted(
        renders_dir.rglob("matrix_preview.*"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not outputs:
        raise RuntimeError("Render completed but no output media file was found.")

    return str(outputs[0].relative_to(workspace_root)), media_type
