import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(10, 6))

# Main Container
container = patches.Rectangle((0.1, 0.1), 0.8, 0.8, fill=True, color='#f0f0f0', ec='black', lw=2)
ax.add_patch(container)
ax.text(0.5, 0.85, 'Docker Compose', fontsize=16, ha='center', fontweight='bold')

# Frontend Box
frontend = patches.Rectangle((0.15, 0.4), 0.2, 0.3, fill=True, color='#61dafb', ec='black')
ax.add_patch(frontend)
ax.text(0.25, 0.55, 'Frontend\n(React.js)\nWebSockets', fontsize=12, ha='center', va='center')

# Backend Box
backend = patches.Rectangle((0.45, 0.4), 0.2, 0.3, fill=True, color='#4584b6', ec='black')
ax.add_patch(backend)
ax.text(0.55, 0.55, 'Backend API\n(FastAPI)\nFace Detection\nNo OpenCV', fontsize=12, ha='center', va='center')

# Database Box
db = patches.Rectangle((0.45, 0.15), 0.2, 0.15, fill=True, color='#336791', ec='black')
ax.add_patch(db)
ax.text(0.55, 0.225, 'Database\n(PostgreSQL)\nStore ROI', fontsize=12, ha='center', va='center', color='white')

# Client Box (Outside)
client = patches.Rectangle((0.8, 0.4), 0.15, 0.3, fill=True, color='#e0e0e0', ec='black', linestyle='--')
ax.add_patch(client)
ax.text(0.875, 0.55, 'Client\n(Browser)\nWebcam', fontsize=12, ha='center', va='center')

# Arrows
ax.annotate('', xy=(0.45, 0.55), xytext=(0.35, 0.55), arrowprops=dict(arrowstyle="<->", lw=2))
ax.annotate('', xy=(0.55, 0.4), xytext=(0.55, 0.3), arrowprops=dict(arrowstyle="->", lw=2))
ax.annotate('', xy=(0.8, 0.55), xytext=(0.65, 0.55), arrowprops=dict(arrowstyle="<->", lw=2))

ax.axis('off')
plt.title('Face Detection System Architecture', fontsize=18)
plt.tight_layout()
plt.savefig('/Users/rohanbabbar/Projects/FaceDetectionSystem/architecture.png', dpi=300, bbox_inches='tight')
