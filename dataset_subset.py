import numpy as np

# load the raw data from a .npy file
raw = np.load("data/user_movie_rating.npy")

# randomly select 20000 users from the raw data (should get ~ 50 pairs with JS >0.5)
id_unique = np.unique(raw[:, 0])
np.random.seed(190811)
id_selected = np.random.choice(id_unique, size=20000, replace=False)

# subset the raw data to only include the selected users
subset = raw[np.isin(raw[:, 0], id_selected)]

# check the dimensions of the subset
print(subset.shape, len(np.unique(subset[:, 0])))

# save the subset to a new .npy file
np.save("data/subset_data.npy", subset)