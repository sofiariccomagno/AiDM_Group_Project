# Usage:
#     python sofia_submission_ready.py <seed>
#
# for example:
#     python sofia_submission_ready.py 190811
#
# The seed is read positionally from the command line. If none is given,
# it defaults to 190811.
#
# Expected folder structure, with the command run from the top directory:
#
#     <this directory>/
#         sofia_submission_ready.py
#         data/
#             user_movie_rating.npy
#
# Output: result.txt, written to the directory the command is run from,
# one pair per line as "u1,u2" with u1 < u2.
# 
# 
# Imports
import numpy as np 
from scipy import sparse
import sys

# Set seed 
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 190811 # assuming seed is passed as second command line argument, otherwise use default seed 
rng = np.random.default_rng(seed)

# Load full data
data = np.load("data/user_movie_rating.npy")
data = data[:, :2] # Remove movie ratings 

# Data preprocessing
n_users = data[:, 0].max() 
n_movies = data[:, 1].max() 

# Convert to CSR format
m = sparse.csr_matrix(
    arg1 = (np.ones(len(data), dtype = np.uint8), # Values (1s) that we'll put in the matrix
            (data[:, 0] - 1, data[:, 1] - 1)), # Coordinates, where to put the 1's 
    shape = (n_users, n_movies))

# Minhash function
def min_hash(m, h, rng):
    """
    Compute the minhash signatures for a given sparse matrix m.
    
    Parameters:
    m : scipy.sparse.csr_matrix
        The input sparse matrix where rows represent users and columns represent movies.
    h : int
        The number of minhash signatures to compute.
    rng : numpy.random.Generator
        A random number generator for creating permutations.
        
    """
    n_signature = h
    signatures = np.zeros((n_signature, m.shape[0]), dtype = np.uint16) # Use uint16 to save memory

    # Check that there are no users with no movies rated (i.e., no empty rows in the CSR matrix)
    assert np.all(np.diff(m.indptr) > 0)  

    # Create a random permutation for each signature
    for i in range(n_signature):
        perm = rng.permutation(m.shape[1]).astype(np.uint16)
        # Get their signature value by taking the minimum
        signatures[i] = np.minimum.reduceat(perm[m.indices], m.indptr[:-1])

    return signatures

# Run minhash function
h = 150
signatures = min_hash(m, h, rng)

# Split the signature matrix into b horizontal strips of r rows
b = 30  # Number of bands
r = 5   # Rows per band
bands = []
for i in range(0, b*r, r):
    bands.append(signatures[i:i+r, :])

# Function to calculate Jaccard similarity
def calc_jaccard(user1, user2):
    """Exact Jaccard similarity of two users' rated-movie sets."""

    # Each user's movie ids, as a view into the CSR index array
    movies1 = m.indices[m.indptr[user1]:m.indptr[user1 + 1]]
    movies2 = m.indices[m.indptr[user2]:m.indptr[user2 + 1]]

    n1, n2 = len(movies1), len(movies2)

    # JS <= smaller/larger, so a size ratio below the threshold rules the pair out
    if min(n1, n2) / max(n1, n2) < 0.5:
        return 0.0

    # assume_unique is safe: CSR indices are sorted and distinct within a row
    intersection = len(np.intersect1d(movies1, movies2, assume_unique=True))
    union = n1 + n2 - intersection

    return intersection / union

similar_pairs = set()

# Counters for the report
n_candidates = n_after_signature = 0

# Create output file
open("result.txt", "w").close()

for band in bands:
    # key: the band's r-tuple
    # value: users holding it
    band_buckets = {}
    
    band_users = np.ascontiguousarray(band.T)

    for user in range(n_users):
        subvector = band_users[user].tobytes()

        # Create the bucket the first time this key appears
        if subvector not in band_buckets:
            band_buckets[subvector] = []

        band_buckets[subvector].append(user)

    # The dict is complete, so now read off the collisions
    for users in band_buckets.values():

        # A bucket with one user produces no pairs
        if len(users) > 1:

            for i in range(len(users)):
                for j in range(i + 1, len(users)):
                    n_candidates += 1

                    # Cheap estimate from the signatures, before touching the sets
                    agree = np.count_nonzero(signatures[:, users[i]] == signatures[:, users[j]])
                    if agree < 0.35 * h:
                        continue
                    n_after_signature += 1

                    # Exact similarity, only for survivors
                    if calc_jaccard(users[i], users[j]) > 0.5:
                        pair = (users[i], users[j])

                        # Store the similar pair in the set to avoid duplicates
                        if pair not in similar_pairs:
                            similar_pairs.add(pair)

                            # Store the similar pair in the output file
                            with open("result.txt", "a") as f:
                                f.write(f"{users[i] + 1},{users[j] + 1}\n")

print(f"Candidate pairs examined: {n_candidates:,}")
print(f"Passed signature filter: {n_after_signature:,}")
print(f"Similar pairs (J > 0.5): {len(similar_pairs):,}")                               