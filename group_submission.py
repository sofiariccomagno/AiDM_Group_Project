# Imports
import numpy as np 
from scipy import sparse
import sys

# Set seed 
######## To check, how do they pass seed argument when testing #########
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 190811 # assuming seed is passed as second command line argument, otherwise use default seed 
rng = np.random.default_rng(seed)

# Load full data
######## To check, where does the program expect the data to be located #########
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
        perm = rng.permutation(m.shape[1])
        # Get their signature value by taking the minimum
        signatures[i] = np.minimum.reduceat(perm[m.indices], m.indptr[:-1])

# Run minhash function
# h = TO DO # Number of minhash signatures
# signatures = min_hash(m, h, rng)