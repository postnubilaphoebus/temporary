import skimage
import os
import shutil

data_dir = "/media/laurids/Elements/microclot_images/final_predictions_network" # set this as the directory from which you read
target_dir = "/media/laurids/Elements/microclot_images/passed_csvs"  # set this to your destination

os.makedirs(target_dir, exist_ok=True)

filenames = os.listdir(data_dir)
for fname in filenames:
    if not fname.endswith(".csv"):
        continue
    if "2402" in fname:
        continue
    
    base = fname.split("output")[0]
    primary = os.path.join(data_dir, base + "_mask.tif")
    fallback = os.path.join(data_dir, base + "mask.tif")
    try:
        mask_img = skimage.io.imread(primary)
    except Exception:
        try:
            mask_img = skimage.io.imread(fallback)
        except Exception as e:
            print(f"Could not read mask for {fname}: tried {primary} and {fallback} ({e})")
            continue
        
    boundary_pixels = mask_img.shape[1] // 10 # if the image is too close to the boundary, it will be in the 10% next to it
    vals = mask_img[:, :boundary_pixels].sum() + mask_img[:, mask_img.shape[1]-boundary_pixels:].sum()
    coverage = (mask_img > 0).mean() # getting rid of masks that aren't large enough (smaller than 25% of the image)
    if coverage < 0.25 or vals > 0:
        continue
    shutil.copy2(os.path.join(data_dir, fname), os.path.join(target_dir, fname)) # moves files to your target dir
