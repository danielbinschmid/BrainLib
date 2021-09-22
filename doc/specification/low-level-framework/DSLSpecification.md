# DSL Function Specification

## 0. Definitions
- Inputs are values, that must be provided when the function is called
- Outputs are values, that are provided when the function returns after it was called
- Params are values, that must be provided when the function definition is created
  - There may be default values for some params
- Datatypes
    - Vector: normalized vector
    - UVector: unnormalized vector
    - int inputs can be implizitly coverted into floats

## 1. VSA functions

### 1.1 Bind

Params|Input|Output|Description
---|---|---|---
normalize=true|Vector[]|Vector|Binds an array of vectors and normalizes the result, creates a new vector if new_vector
normalize=false|Vector[]|UVector|Binds an array of vectors, createa a new vector if new_vector
normalize=true|UVector[]|Vector|Binds an array of unnormalized vectors and normalizes the result, creates a new vector if new_vector
normalize=false|UVector[]|Vector|Binds an array of unnormalized vectors, creates a new vector if new_vector

### 1.2 Bundle

Params|Input|Output|Description
---|---|---|---
normalize=true|Vector[]|Vector|Bundles an array of vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
normalize=false|Vector[]|UVector|Bundles an array of vector, creates a new vector if new_vector, the weighting for each vector = 1
normalize=true|UVector[]|Vector|Bundles an array of unnormalized vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
normalize=false|UVector[]|UVector|Bundles an array of unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
normalize=true|(UVector[], Vector[])|Vector|Bundles an array of unnormalized vectors and an array of normalized vectors and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
normalize=false|(UVector[], Vector[])|UVector|Bundles an array of unnormalized vectors and an array of normalized vectors, creates a new vector if new_vector, the weighting for each vector = 1
normalize=true|(Vector, float)[]|Vector|Bundles an array of vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
normalize=false|(Vector, float)[]|UVector|Bundles an array of vector-weighting-pairs, creates a new vector if new_vector
normalize=true|(UVector, float)[]|Vector|Bundles an array of unnormalized vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
normalize=false|(UVector, float)[]|UVector|Bundles an array of unnormalized vector-weighting-pairs, creates a new vector if new_vector
normalize=true|((UVector, float)[], (Vector, float)[])|Vector|Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs and normalizes the result, creates a new vector if new_vector
normalize=false|((UVector, float)[], (Vector, float)[])|UVector|Bundles an array of unnormalized vector-weighting-pairs and an array of normalized vector-weighting-pairs, creates a new vector if new_vector

### 1.3 Permutate
Input|Output|Description
---|---|---
Vector|Vector|Permutates a vector with the specified permutation one time, creates a new vector if new_vector
UVector|UVector|Permutates an unnormalized vector with the specified permutation one time, creates a new vector if new_vector
(Vector, int)|Vector|Permutates a vector with the specified permutation a given amount of times, creates a new vector if new_vector
(UVector, int)|UVector|Permutates an unnormalized vector with the specified permutation a permutation the given amount of times, creates a new vector if new_vector

### 1.4 Unbind

Params|Input|Output|Description
---|---|---|---
normalize=true|Vector[]|Vector|Unbinds all except the first vector from the first vector and normalizes the result, creates a new vector if new_vector
normalize=false|Vector[]|UVector|Unbinds all except the first vector from the first vector, createa a new vector if new_vector
normalize=true|UVector[]|Vector|Unbinds all except the first vector from the first vector (all unnormalized) and normalizes the result, creates a new vector if new_vector
normalize=false|UVector[]|Vector|Unbinds all except the first vector from the first vector (all unnormalized), creates a new vector if new_vector

### 1.5 Unbundle

Params|Input|Output|Description
---|---|---|---
normalize=true|Vector[]|Vector|Unbundle all except the first vector from the first vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
normalize=false|Vector[]|UVector|Unbundle all except the first vector from the first vector, creates a new vector if new_vector, the weighting for each vector = 1
normalize=true|UVector[]|Vector|Unbundle all except the first vector from the first vector (all unnormalized) and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
normalize=false|UVector[]|UVector|Unbundle all except the first vector from the first vector (all unnormalized), creates a new vector if new_vector, the weighting for each vector = 1
normalize=true|(UVector[], Vector[])|Vector|Unbundle all normalized vectors and all except the first unnormalized vectors from the first unnormalized vector and normalizes the result, creates a new vector if new_vector, the weighting for each vector = 1
normalize=false|(UVector[], Vector[])|UVector|Unbundle all normalized vectors and all except the first unnormalized vectors from the first unnormalized vector, creates a new vector if new_vector, the weighting for each vector = 1
normalize=true|(Vector, float)[]|Vector|Unbundle all except the first vector-weighting-pairs from the first one and normalizes the result, creates a new vector if new_vector
normalize=false|(Vector, float)[]|UVector|Unbundle all except the first vector-weighting-pairs from the first one, creates a new vector if new_vector
normalize=true|(UVector, float)[]|Vector|Unbundle all except the first unnormalized vector-weighting-pairs from the first one and normalizes the result, creates a new vector if new_vector
normalize=false|(UVector, float)[]|UVector|Unbundle all except the first unnormalized vector-weighting-pairs from the first one, creates a new vector if new_vector
normalize=true|((UVector, float)[], (Vector, float)[])|Vector|Unbundle all normalized vector-weighting-paris and all except the first unnormalized vector-weighting-paris from the first one and normalizes the result, creates a new vector if new_vector
normalize=false|((UVector, float)[], (Vector, float)[])|UVector|Unbundle all normalized vector-weighting-paris and all except the first unnormalized vector-weighting-paris from the first one, creates a new vector if new_vector

### 1.6 Unpermutate

Input|Output|Description
---|---|---
Vector|Vector|Unpermutates a vector with the specified permutation one time, creates a new vector if new_vector
UVector|UVector|Unpermutates an unnormalized vector with the specified permutation one time, creates a new vector if new_vector
(Vector, int)|Vector|Unpermutates a vector with the specified permutation a given amount of times, creates a new vector if new_vector
(UVector, int)|UVector|Unpermutates an unnormalized vector with the specified permutation a permutation the given amount of times, creates a new vector if new_vector

### 1.7 Normalize

Input|Output|Description
---|---|---
UVector|Vector|Normalizes a vector, creates a new vector if new_vector

### 1.8 CalcSimilarity
Input|Output|Description
---|---|---
(Vector, Vector)|float|Calculates the similarity between two vectors, returns a normalized similarity (0 if orthogonal, 1 if identical, -1 if inverse)
(UVector, UVector)|float|Calculates the similarity between two unnormalized vectors, returns a normalized similarity (0 if orthogonal, 1 if identical, -1 if inverse)

### 1.9 RandomVector

Input|Output|Description
---|---|---
Void|Vector|Creates a new random normalized vector

### 1.10 SetVector

Input|Output|Description
---|---|---
(Vector, Vector)|(Vector, Vector)|Sets a vector to the value of another vector, returns both vectors
(UVector, UVector)|(UVector, UVector)|Sets an unnormalized vector to the value of another unnormalized vector, returns both vectors

### 1.11 Copy

Input|Output|Description
---|---|---
Vector|(Vector, Vector)|Copies a vector, returns both the copy and original vector
UVector|(UVector, UVector)|Copies an unnormalized vector, returns both the copy and original unnormalized vector

## 2. Math functions

### 2.1 Add

Input|Output|Description
---|---|---
(float, float)|float|adds two floating point numbers
(int, int)|int|adds two integers

### 2.2 Sub

Input|Output|Description
---|---|---
(float, float)|float|subtracts the second floating point number from the first floating point number
(int, int)|int|subtracts the second integer from the first integer

### 2.3 Mul

Input|Output|Description
---|---|---
(float, float)|float|multiplies two floating point numbers
(int, int)|int|multiplies two integers

### 2.4 TrueDiv

Input|Output|Description
---|---|---
(float, float)|float|divides two floating point numbers
(int, int)|float|divides two integers, result is the exact floating point number

### 2.5 FloorDiv

Input|Output|Description
---|---|---
(float, float)|float|divides two floating point numbers, floors the result
(int, int)|int|divides two integers, floors the result

### 2.6 And

Input|Output|Description
---|---|---
(bool, bool)|bool|logical AND of two boolean

### 2.7 Or

Input|Output|Description
---|---|---
(bool, bool)|bool|logical OR of two boolean

### 2.8 Xor

Input|Output|Description
---|---|---
(bool, bool)|bool|logical XOR of two boolean

### 2.9 Not

Input|Output|Description
---|---|---
bool|bool|returns the negated input

### 2.10 LesserThan

Input|Output|Description
---|---|---
(float, float)|bool|compares two numbers, returns true if the first value is lesser than the second value

### 2.11 LesserEquals

Input|Output|Description
---|---|---
(float, float)|bool|compares two numbers, returns true if the first value is lesser than or equal to the second value

### 2.12 GreaterThan

Input|Output|Description
---|---|---
(float, float)|bool|compares two numbers, returns true if the first value is greater than the second value

### 2.13 GreaterEquals

Input|Output|Description
---|---|---
(float, float)|bool|compares two numbers, returns true if the first value is greater than or equal to the second value

### 2.14 Equals

Input|Output|Description
---|---|---
(float, float)|bool|compares two numbers, returns true if the first value is equal to the second value
(bool, bool)|bool|returns true if both booleans are eighter true or false
(Vector, Vector)|bool|compares two vectors, returns true if both vectors are identical
(UVector, UVector)|bool|compares two unnormalized vectors, returns true if both vectors are identical

### 2.15 Min

Input|Output|Description
---|---|---
(float, float)|float|returns the minimum of two floating point numbers
(int, int)|int|returns the minimum of two integers

### 2.16 Max

Input|Output|Description
---|---|---
(float, float)|float|returns the maximum of two floating point numbers
(int, int)|int|returns the maximum of two integers

### 2.17 Sqrt

Input|Output|Description
---|---|---
float|float|calculates the square root of a number

### 2.18 Sin

Input|Output|Description
---|---|---
float|float|calculates the sinus of a number

### 2.19 Cos

Input|Output|Description
---|---|---
float|float|calculates the cosinus of a number

### 2.20 Floor

Input|Output|Description
---|---|---
float|float|floors a floating point number (rounds towards negative infinity)

### 2.21 Ceil

Input|Output|Description
---|---|---
float|float|ceils a floating point number (rounds towards positive infinity)

### 2.22 Round

Input|Output|Description
---|---|---
float|float|rounds a floating point number to the next integer (round to nearest, ties to even)

## 3. Core functions

> Note: these are special functions, which do not fit the general schema. Therfore no table is given for these functions

### 3.1 ComposeTuple
- Constructed with a list of functions, all functions must be compatible with the same input
- Input type: same as input of all subfunctions
- Output type: Tuple which consists of all output types of the subfunctions
- Behaviour: pipes the input into all subfunctions, creates a tuple of all results

### 3.2 ComposeArray
- Similar to ComposeTuple, however returns an array instead of a tuple, all functions must be compatible with the same input and have the same output
- Input type: same as for all subfunctions
- Output type: array of the type of all subfunctions
- Behaviour: pipes the input into all subfunctions, creates an array of all results

### 3.3 Const
- Takes a constant value as input
- Input type: Void
- Output type: depends on the constant value, might be bool, float or int
- Behaviour: takes no input and returns the specified constant value

### 3.4 PythonFunction
- Can be used to evaluate a python expression
- Never handeled by the VSAImplementation
- input and output types depend on the provided python functions and have to be specified
- Behaviour: pipes the input into the provided function, and returns the result
- Note: this should only be used if absolutely necessary, as it has a performance impact

### 3.5 Ident
- Identity function
- `Input type == output type`
- Behaviour: returns the input value
- Note: most likely used in combination with Permutate

### 3.6 Perm
- Permutates the input
- List of ints specify the applied permutation
- Input type must be a tuple
- For example, if the input type is (int, float), and the indices is [0, 1, 0], the output type is (int, float, int)
- Only function which can discard input values
- Note: users should always try to use the index operator `[]` instead of using this function directly

### 3.7 Substitution
- Substitutes a function: pipes the output of the inner function into the input of the outer function
- Input type: input type of the inner function
- Output type: output type of the outer function
- Input type of the outer function has to be compatible with the output type of the inner function
- Note: users should always try to use the pipe operator `>>` instead of using this function directly

### 3.8 Foreach
- Calls a function foreach element of an input array
- Input type: Array of type T
- The input type of the provided function must be compatible with T
- The provided function has output type R
- Output type: Void if R is Void, otherwise R[]
- Note: if parallel is set to True, the foreach loop might be executed parallelly

### 3.9 If
- Input is piped into condition, if true the original input is piped into if_function, otherwise piped into else_function
- Input type of condition, if_function and else_funtion have to be compatible
- Output type of if_function and else_function have to be compatible
- Default value vor else_function is Ident()
- condition must have bool as output type

### 3.10 Seq
- Sequentially executes several statements on the same input data
- Input type: same as input type of all subfunctions
- Output type: same as output type of last subfunctions
- All but the last subfunction should have the output type Void, if not they are wrapped in a Perm which returns nothing
- Behaviour: calls all functions in order on the input value, retuns the result of the last function