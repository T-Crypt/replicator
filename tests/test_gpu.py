from replicator import gpu


def test_windows_never_quits_on_an_nvidia_card(monkeypatch):
    monkeypatch.setattr(gpu.sys, "platform", "win32")
    assert gpu.on_nvidia() is False
    assert gpu.nvidia_pids() == set()


def test_windows_rhi_is_d3d11(monkeypatch):
    monkeypatch.setattr(gpu.sys, "platform", "win32")
    env = gpu.pinned_env()
    assert env["QSG_RHI_BACKEND"] == "d3d11"
    assert "VK_ICD_FILENAMES" not in env
