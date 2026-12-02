"""Cut the scene dioramas out of their white backdrop with the sprite pack's pixelfix pipeline
(backdrop flood-fill, sky between branches, JPEG halo, palette, true-pixel grid, closed black outline)."""
import sys, glob, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/home/user/iso/pixelfix'); import pixelfix as pf
S, K = 3, 32
src, out = sys.argv[1], sys.argv[2]
for f in sorted(glob.glob(f'{src}/*.jpg')):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    fg = ~pf.background_mask(a)
    lab, n = ndi.label(fg); sz = ndi.sum(fg, lab, range(1, n + 1))
    keep = 1 + np.nonzero(sz >= sz.max() * .02)[0]          # the block, plus big detached parts (e.g. a far tree); drops sun, leaves, flakes
    big = 1 + int(np.argmax(sz)); m = lab == big
    for i in keep:
        if i == big: continue
        r = lab == i; ys, xs = np.nonzero(r)
        if ndi.distance_transform_edt(~m)[ys, xs].min() < 40: m |= r
    ys, xs = np.nonzero(m); box = (ys.min(), xs.min(), ys.max() + 1, xs.max() + 1)
    sp = pf.convert(a, box, m, S=S, k=K, min_hole=10)
    Image.fromarray(sp).save(os.path.join(out, os.path.basename(f)[:-4] + '.png'))
    print(os.path.basename(f), sp.shape[1], sp.shape[0])
