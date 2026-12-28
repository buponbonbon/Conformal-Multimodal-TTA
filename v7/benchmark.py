# RUN 369 36 historical panels, retrospective purchase and review mixes vs best of two pure policies. Source bootstrap at all three radii.
# RUN 370 Match five proposals per budget. Add three alternative pure orderings, leave joint unchanged.
from portfolio7 import bench,sys
bench(sys.argv[1]=='370')
