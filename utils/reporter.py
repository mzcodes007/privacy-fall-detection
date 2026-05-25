import matplotlib.pyplot as plt

def generate_kinematic_report(velocity_history, fall_frames, threshold, output_filename="post_analysis_report.png"):
    print(f"\n[INFO] Generating Post-Run Kinematic Report...")
    plt.figure(figsize=(12, 5))

    plt.plot(velocity_history, label='Downward Velocity', color='blue', linewidth=1.5)
    plt.axhline(y=threshold, color='red', linestyle='--', label='Critical Fall Threshold')

    for f in fall_frames:
        plt.axvline(x=f, color='red', alpha=0.2)

    plt.title('Post-Incident Kinematic Analysis: Center of Mass Velocity', fontsize=14)
    plt.xlabel('Frame Number')
    plt.ylabel('Velocity (Pixels/Frame)')
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.savefig(output_filename, dpi=300)
    print(f"[SUCCESS] Report saved successfully as '{output_filename}'")
    plt.close()