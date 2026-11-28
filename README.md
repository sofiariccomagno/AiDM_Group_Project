# Love Is Not Fully Blind: Shortlisting Netflix Users Before Measuring Their Compatibility

This repository contains an implementation of MinHash and Locality-Sensitive Hashing to identify pairs of Netflix users with a Jaccard similarity greater than 0.5, based on the films they have rated.

## Repository structure

### Files

-   `lsh.py` contains the final implementation of the MinHash and LSH algorithm.
-   `lsh_experiments.py` runs several experiments with different seeds to evaluate the algorithm's behaviour.
-   `lsh_implementation.ipynb` is the Jupyter notebook used during the development to build and test the algorithm.

### Directories

The following directories are not included in the Git repository:

-   `data/` contains the input data used by the algorithm.
-   `results/` contains the results of the final implementation and experiments.

The `data` and `results` folders are not included in the Git repository. The input data `user_movie_rating.npy` should be placed in the `data/` directory before running the script. The `results/` directory is created automatically if it does not exist.

### 

## Running the implementation

First create a data folder in the root? directory and put the user_movie_rating.npy file in there. Then you can run the script.

First create a `data/` directory in the repository's root directory and place `user_movie_rating.npy` inside it.

Run the script from the root directory using:

`python lsh.py <seed>`

The seed is optional, and the default seed is set as 190811

The resulting pairs are saved to `results/result.txt` with one pair per line, in the format `u1, u2` (where u1 \< u2). The script also prints the number of candidate pairs, pairs passing the signature filter, and unique pairs with Jaccard similarity greater than 0.5.
