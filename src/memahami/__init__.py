def main():
    """Pintu masuk program. Dijalankan dengan: uv run memahami"""
    # import di dalam fungsi supaya `import memahami.models` (mis. saat tes)
    # tidak ikut memuat library AI dan Marketstack.
    from memahami.cli import main as jalankan
    jalankan()
