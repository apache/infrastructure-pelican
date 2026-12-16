import os
import shutil
import tempfile
from types import SimpleNamespace

import plugins.asfcopy as asfcopy


def test_copy_trees_nothing_to_copy(capsys):
    pel_ob = SimpleNamespace(
        settings={"OUTPUT_PATH": "/tmp/out", "PATH": "/tmp/src", "ASF_COPY": None}
    )
    asfcopy.copy_trees(pel_ob)
    captured = capsys.readouterr()
    assert "Nothing to copy" in captured.out


def test_copy_trees_copies_tree(capsys):
    src_dir = tempfile.mkdtemp()
    dst_dir = tempfile.mkdtemp()
    tree = "subdir"
    os.makedirs(os.path.join(src_dir, tree))
    with open(os.path.join(src_dir, tree, "file.txt"), "w") as f:
        f.write("hello")

    pel_ob = SimpleNamespace(
        settings={"OUTPUT_PATH": dst_dir, "PATH": src_dir, "ASF_COPY": [tree]}
    )
    asfcopy.copy_trees(pel_ob)
    captured = capsys.readouterr()
    assert "Nothing to copy" not in captured.out
    assert os.path.exists(os.path.join(dst_dir, tree, "file.txt"))
    with open(os.path.join(dst_dir, tree, "file.txt")) as f:
        assert f.read() == "hello"

    # Cleanup
    shutil.rmtree(src_dir, ignore_errors=True)
    shutil.rmtree(dst_dir, ignore_errors=True)


def test_copy_trees_missing_tree_raises():
    src_dir = tempfile.mkdtemp()
    dst_dir = tempfile.mkdtemp()
    pel_ob = SimpleNamespace(
        settings={"OUTPUT_PATH": dst_dir, "PATH": src_dir, "ASF_COPY": ["nonexistent"]}
    )
    try:
        asfcopy.copy_trees(pel_ob)
        assert False, "Expected an exception"
    except Exception:
        pass
    shutil.rmtree(src_dir, ignore_errors=True)
    shutil.rmtree(dst_dir, ignore_errors=True)


def test_tb_finalized_reraises():
    src_dir = tempfile.mkdtemp()
    dst_dir = tempfile.mkdtemp()
    pel_ob = SimpleNamespace(
        settings={"OUTPUT_PATH": dst_dir, "PATH": src_dir, "ASF_COPY": ["nonexistent"]}
    )
    try:
        asfcopy.tb_finalized(pel_ob)
        assert False, "Expected an exception"
    except Exception:
        pass
    shutil.rmtree(src_dir, ignore_errors=True)
    shutil.rmtree(dst_dir, ignore_errors=True)
