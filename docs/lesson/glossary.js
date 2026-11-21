/*
 * Hover definitions for the lesson.
 *
 * In index.html, mark a word with:   <span class="term" data-term="prime">primes</span>
 * Hovering (or tapping) it shows `short`; the "More" button reveals `long`.
 * Each entry is written once here and reused anywhere on the page.
 */
window.GLOSSARY = {
  prime: {
    title: "Prime number",
    short: "A whole number greater than 1 whose only divisors are 1 and itself: 2, 3, 5, 7, 11, 13, …",
    long: "Every whole number greater than 1 can be written as a product of primes in exactly one way " +
          "(for example 143 = 11 × 13). Multiplying primes is easy; going back from the product to the " +
          "primes (factoring) is believed to be very hard when the primes are large. RSA is built on that gap.",
  },
  mod: {
    title: "mod (remainder)",
    short: "x mod n is the remainder after dividing x by n. Example: 17 mod 5 = 2.",
    long: "Working \"mod n\" means only remainders 0, 1, …, n − 1 exist, like a clock with n hours: " +
          "after n − 1 comes 0 again. We write a ≡ b (mod n) when a and b leave the same remainder. " +
          "RSA does all its arithmetic mod n, which keeps the numbers small and makes the operations " +
          "hard to undo without the secret.",
  },
  modulus: {
    title: "Modulus n",
    short: "n = p × q, the product of the two secret primes. It is part of the public key.",
    long: "Everyone sees n. Its two prime factors p and q stay secret. Anyone who can split n back into " +
          "p and q can rebuild the private key, so the security of RSA is exactly the difficulty of " +
          "factoring n. Real keys use an n of 2048 bits or more (over 600 decimal digits).",
  },
  phi: {
    title: "φ(n), Euler's totient",
    short: "The count of numbers from 1 to n that share no factor with n. For n = p × q it is (p − 1)(q − 1).",
    long: "φ(n) is the cycle length of exponents mod n: for any m coprime to n, m^φ(n) ≡ 1 (mod n) " +
          "(Euler's theorem). That is why choosing e × d ≡ 1 (mod φ(n)) makes decryption undo encryption. " +
          "Computing φ(n) needs p and q, which is why only the key owner can compute d.",
  },
  coprime: {
    title: "Coprime",
    short: "Two numbers are coprime if their greatest common divisor is 1. Example: 8 and 15.",
    long: "Coprime numbers share no prime factor. The public exponent e must be coprime to φ(n); " +
          "otherwise no matching private exponent d exists. The greatest common divisor is computed " +
          "quickly with Euclid's algorithm.",
  },
  publicKey: {
    title: "Public key (n, e)",
    short: "The pair (n, e). Anyone may know it and use it to encrypt messages for its owner.",
    long: "e is the public exponent, usually 65537 in real systems. Encrypting a number m means " +
          "computing c = m^e mod n. Knowing (n, e) is not enough to decrypt: that needs d.",
  },
  privateKey: {
    title: "Private key d",
    short: "The secret exponent d that undoes encryption: m = c^d mod n.",
    long: "d is the inverse of e modulo φ(n): e × d ≡ 1 (mod φ(n)). Computing it requires φ(n), " +
          "and computing φ(n) requires the primes p and q. So whoever factors n can compute d.",
  },
  period: {
    title: "Period (order) r",
    short: "The smallest r > 0 with a^r ≡ 1 (mod n): how many multiplications by a it takes to get back to 1.",
    long: "Example: a = 7, n = 15 gives 7, 4, 13, 1, so r = 4. After that the powers repeat the same cycle " +
          "forever: a^(k + r) ≡ a^k. The period exists whenever a shares no factor with n, and it always " +
          "divides φ(n). Shor's algorithm is, at its heart, a fast way to find r.",
  },
  gcd: {
    title: "gcd (greatest common divisor)",
    short: "The largest number that divides both. gcd(12, 15) = 3. gcd(8, 15) = 1.",
    long: "Euclid's algorithm computes it fast: replace (a, b) by (b, a mod b) until the remainder is 0; " +
          "the last non-zero remainder is the gcd. Example: gcd(15, 3): 15 = 5 × 3 + 0, so it is 3. " +
          "The number of steps grows only with the number of digits, so it is fast even for 2048-bit numbers.",
  },
  diffSquares: {
    title: "Difference of squares",
    short: "X² − 1 = (X − 1)(X + 1). Example: 16 − 1 = 15 = 3 × 5.",
    long: "With X = a^(r/2), the number a^r − 1 splits into two brackets, (a^(r/2) − 1)(a^(r/2) + 1). " +
          "n divides the product, but (if the checks pass) neither bracket alone, so each of n's two primes " +
          "must sit in a different bracket.",
  },
  blackBox: {
    title: "Black box",
    short: "A step we use by its inputs and outputs only, without looking inside yet.",
    long: "For the quantum part of Shor's algorithm, it is enough at first to know its contract: given a and n, " +
          "it returns one number y with y / 2^m close to s / r. Section 5 opens the quantum black box and explains how.",
  },
  countingQubits: {
    title: "Counting qubits (m)",
    short: "The qubits whose measurement gives y. With m of them, y can take 2^m values (0 to 2^m − 1).",
    long: "Shor's algorithm uses m = 2 × (number of bits of n). That makes 2^m at least n², which is fine-grained " +
          "enough for the classical step to recover s / r exactly from y / 2^m. For n = 15 (4 bits), m = 8 and y " +
          "ranges over 256 values.",
  },
  probabilistic: {
    title: "Random (probabilistic) output",
    short: "Measuring a quantum state gives one outcome at random, with fixed probabilities.",
    long: "Running the quantum black box twice with the same a and n can give different values of y. The probabilities are " +
          "concentrated on the useful values (near multiples of 2^m / r), so most runs give a y that reveals r, " +
          "and a useless run is simply repeated.",
  },
  contFrac: {
    title: "Continued fractions",
    short: "A fast method to find the simple fraction closest to a given number, e.g. 0.7495 → 3/4.",
    long: "Write x = a0 + 1/(a1 + 1/(a2 + …)) and cut it off at each level: each cut gives a fraction (a convergent) " +
          "that is the best approximation with that size of denominator. Classic part 2 keeps the last convergent " +
          "whose denominator is smaller than n; that denominator is r, or a divisor of r.",
  },
  bits: {
    title: "Bits (key size)",
    short: "The number of binary digits needed to write n. Each extra bit doubles the size of n.",
    long: "A 4-bit number is at most 15; a 12-bit number at most 4,095. RSA key sizes are given in bits: " +
          "2048 bits is a number with about 617 decimal digits. Work that grows with n itself (like listing powers) " +
          "doubles with every extra bit.",
  },
  exponential: {
    title: "Exponential growth",
    short: "Work that multiplies by a fixed factor with every extra bit, like 2^bits.",
    long: "Doubling per bit means 10 extra bits cost about 1,000 times more, and 100 extra bits about 10^30 times " +
          "more. No improvement in hardware keeps up with that, which is why exponential methods fail for large keys.",
  },
  polynomial: {
    title: "Polynomial growth",
    short: "Work that grows like a power of the number of bits, such as bits³.",
    long: "Doubling the key size multiplies bits³ by only 8. Problems with polynomial-time algorithms are considered " +
          "tractable. Shor's algorithm factors with roughly bits³ quantum operations, which is why it threatens RSA.",
  },
  gnfs: {
    title: "Number field sieve",
    short: "The fastest known classical factoring method for large numbers.",
    long: "Its cost grows faster than any polynomial in the number of bits but slower than exponential " +
          "(\"sub-exponential\"). It was used for all recent factoring records, including RSA-250 (829 bits, 2020) " +
          "and RSA-896 (896 bits, 2026). For 2048-bit keys it is still far out of reach.",
  },
  qubit: {
    title: "Qubit",
    short: "The quantum version of a bit: a unit vector α|0⟩ + β|1⟩ with |α|² + |β|² = 1.",
    long: "|0⟩ = (1, 0)ᵀ and |1⟩ = (0, 1)ᵀ are its two basis states. Measuring it gives 0 with probability |α|² " +
          "and 1 with probability |β|², and afterwards the qubit is in the state that was measured. Physically it " +
          "can be a tiny superconducting circuit, a trapped ion, a photon, and so on.",
  },
  basisState: {
    title: "Basis state",
    short: "A state with a single 1 in its vector: |0⟩ = (1, 0)ᵀ, |1⟩ = (0, 1)ᵀ, or |k⟩ for a register.",
    long: "For a register of m qubits, |k⟩ is the vector of length 2^m with a 1 in position k (counting from 0) " +
          "and 0 elsewhere. These are the states a measurement can return. Every other state is a mix " +
          "(a linear combination) of them.",
  },
  amplitude: {
    title: "Amplitude",
    short: "The number in front of a basis state. Its size squared is the probability: P = |amplitude|².",
    long: "Amplitudes can be negative or complex, unlike probabilities. Two states can have the same probabilities " +
          "but different signs, and then behave differently in later steps: amplitudes can add up or cancel " +
          "(interference). That is what quantum algorithms exploit.",
  },
  register: {
    title: "Register",
    short: "A group of qubits read together as one number, written in binary.",
    long: "A 4-qubit register in the state |0101⟩ holds 5. It can also hold a mix of numbers, such as " +
          "(|3⟩ + |5⟩)/√2. \"Register\" is a naming convention: physically the machine is a row of qubits, and we " +
          "decide which ones form which register.",
  },
  unitary: {
    title: "Unitary matrix",
    short: "A matrix U with U†U = I (U† is the conjugate transpose). Every quantum operation is one.",
    long: "Unitary matrices preserve the length of vectors, so total probability stays 1, and they are always " +
          "reversible (U⁻¹ = U†). A permutation matrix (exactly one 1 in every row and column) is unitary: that is " +
          "why \"multiply by a mod N\" is a valid quantum operation when a and N are coprime.",
  },
  tensor: {
    title: "Tensor product (⊗)",
    short: "How the states of separate parts combine into the state of the whole system.",
    long: "For two qubits, (α|0⟩ + β|1⟩) ⊗ (γ|0⟩ + δ|1⟩) = αγ|00⟩ + αδ|01⟩ + βγ|10⟩ + βδ|11⟩. A system of m + L " +
          "qubits has 2^(m+L) basis states, one for every combination. States that can't be written as a product " +
          "of parts are called entangled.",
  },
  superposition: {
    title: "Superposition",
    short: "A state that is a mix of several basis states at once, such as (|0⟩ + |1⟩)/√2.",
    long: "A register in superposition holds several numbers at the same time, each with its own amplitude. " +
          "A measurement returns only one of them, at random. The point of a quantum algorithm is to make the " +
          "amplitudes interfere before measuring, so that the useful answers become likely.",
  },
  entanglement: {
    title: "Entanglement",
    short: "A joint state that can't be written as (state of part A) ⊗ (state of part B).",
    long: "In an entangled state the parts depend on each other: measuring one changes what the other can be. " +
          "Example: (|0⟩|0⟩ + |1⟩|1⟩)/√2. It is created only by gates that act on several qubits together, where " +
          "one qubit controls what happens to another. Superposition alone, even of many qubits, is not entanglement.",
  },
  hadamard: {
    title: "Hadamard gate H",
    short: "H = (1/√2)[[1, 1], [1, −1]]: H|0⟩ = (|0⟩ + |1⟩)/√2 and H|1⟩ = (|0⟩ − |1⟩)/√2.",
    long: "The columns of the matrix are the images of |0⟩ and |1⟩. H is unitary, and its own inverse (H·H = I), " +
          "so applying it twice changes nothing. On m qubits, H applied to each one is the 2^m × 2^m matrix " +
          "H⊗…⊗H, with all entries ±1/√2^m; applied to |0…0⟩ it gives the equal superposition of every number.",
  },
  permutation: {
    title: "Permutation matrix",
    short: "A matrix with exactly one 1 in every row and every column: it only reshuffles basis states.",
    long: "Applied to a basis state, it returns another basis state, and no two inputs give the same output. Its columns " +
          "are distinct basis vectors, hence orthonormal, so it is always unitary. \"Multiply by a mod N\" is a " +
          "permutation of the numbers 0 … N − 1 exactly when a and N are coprime.",
  },
  controlled: {
    title: "Controlled gate",
    short: "A gate that acts on some qubits only when a control qubit is 1, and does nothing when it is 0.",
    long: "If the control qubit is in a superposition, the gate acts in the branch where it is 1 and not in the branch " +
          "where it is 0. That makes the two qubits' states depend on each other: controlled gates are how " +
          "entanglement is created. Controlled-U^k uses each counting qubit as the control of one multiplication.",
  },
  repeatedSquaring: {
    title: "Repeated squaring",
    short: "Computing a, a², a⁴, a⁸, … mod N by squaring the previous value each time.",
    long: "Each step is one multiplication, so a^(2^j) mod N for j = 0 … m − 1 takes only m multiplications, even when " +
          "2^j is huge. Combining them according to the binary digits of k gives a^k mod N quickly. RSA uses the same " +
          "trick to compute m^e mod n.",
  },
  measurement: {
    title: "Measurement",
    short: "Reading a register: you get one basis state at random, with probability |amplitude|², and the state becomes that basis state.",
    long: "Measuring only part of a system (one register) gives a value v with probability equal to the total of all " +
          "terms with that value. Afterwards only those terms remain, rescaled so the probabilities add up to 1 again. " +
          "This sudden change is often called \"collapse\". If the registers were entangled, measuring one changes what the other can be.",
  },
  comb: {
    title: "Comb",
    short: "A state made of evenly spaced values with equal amplitude: k0, k0 + r, k0 + 2r, …",
    long: "After measuring the bottom register, the top register holds a comb whose spacing is the period r and whose " +
          "starting point k0 is random. A single measurement of it gives one random tooth, which says nothing about the " +
          "spacing; the inverse quantum Fourier transform turns the spacing into something measurable.",
  },
  tooth: {
    title: "Tooth (of a comb)",
    short: "One of the evenly spaced values in a comb: in k0, k0 + r, k0 + 2r, …, each value is a tooth.",
    long: "Nothing to do with teeth in the usual sense: the word comes from the picture of a hair comb, a row of evenly " +
          "spaced spikes. Each tooth is one value of k that survived the measurement of the bottom register, and all teeth " +
          "have the same amplitude. Their spacing is the period r.",
  },
  phase: {
    title: "Phase",
    short: "The direction of an amplitude when drawn as an arrow. e^(iθ) is the arrow of length 1 at angle θ.",
    long: "A complex number has a size and a direction. e^(iθ) = cos θ + i sin θ has size 1 and points at angle θ " +
          "(0 points right, angles turn anticlockwise). Multiplying by e^(iθ) rotates an arrow by θ without changing its " +
          "length. Measurement only sees the size (probability = size²), but phases decide whether amplitudes add up or cancel.",
  },
  qft: {
    title: "Quantum Fourier transform (QFT)",
    short: "The unitary F that turns each number state |j⟩ into the wave with frequency j. Its inverse F† turns waves back into numbers.",
    long: "It is the discrete Fourier transform from signal processing, applied to the 2^m amplitudes of a register. " +
          "In Shor's algorithm only F† is applied: it turns the repeating pattern left by the earlier steps into peaks that a " +
          "measurement can read. On a quantum computer it takes only about m²/2 gates.",
  },
  fourierBasis: {
    title: "Wave basis (Fourier basis)",
    short: "The M waves |φ0⟩, …, |φ(M−1)⟩: a second set of basis vectors, alongside the number states |0⟩, …, |M−1⟩.",
    long: "Every state can be written either as a mix of numbers or as a mix of waves; both describe the same vector. " +
          "|φj⟩ = (1/√M) Σ e^(2πi·j·k/M) |k⟩ has every amplitude of the same size, with a phase that turns by j/M of a circle " +
          "per step of k. Different waves are orthogonal. F turns |j⟩ into |φj⟩.",
  },
  rootsOfUnity: {
    title: "Roots of unity",
    short: "The M arrows e^(2πi·s/M), s = 0 … M − 1, evenly spaced around the circle. Their sum is 0.",
    long: "Raising any of them to the power M gives 1, hence the name. Because they are spread evenly, adding them head to tail " +
          "goes once around and returns to the start, so the total is 0. This cancellation is why different waves are " +
          "orthogonal, and why F† turns a comb into sharp peaks.",
  },
  interference: {
    title: "Interference",
    short: "When amplitudes are added, arrows pointing the same way reinforce each other and arrows pointing opposite ways cancel.",
    long: "Amplitudes are complex numbers, so adding them is adding arrows. If the arrows line up, the total is long and that outcome " +
          "becomes likely (constructive interference). If they point in spread-out directions, they cancel and the outcome becomes " +
          "unlikely (destructive interference). The inverse Fourier transform is arranged so that the wrong answers cancel and the " +
          "outcomes y close to s·M/r reinforce."
  },
  convergent: {
    title: "Convergent",
    short: "One of the fractions produced by continued fractions: each is the closest fraction to the number for its size of denominator.",
    long: "Cutting a continued fraction off after 1, 2, 3, … steps gives a sequence of fractions that get closer and closer to the " +
          "number. For 11/64 they are 0, 1/5, 1/6, 5/29 and 11/64. Shor's algorithm keeps the last one whose denominator is below N."
  },
  lcm: {
    title: "Least common multiple",
    short: "The smallest number that two numbers both divide: lcm(2, 3) = 6, lcm(4, 6) = 12.",
    long: "If two runs each give a denominator that divides the period r, then r is a multiple of both, so the least common multiple " +
          "of the two is a good next guess for r."
  },
  eigenvector: {
    title: "Eigenvector",
    short: "A state that an operation leaves unchanged apart from one overall factor; for a unitary, that factor is a turn e^(2πi·θ).",
    long: "U|λ⟩ = e^(2πi·θ)|λ⟩: the operation does not mix the state into anything else, it only turns it as a whole. The turn θ is " +
          "called the phase (or eigenvalue phase). For Shor's U, the eigenvectors are combinations of the cycle of powers of a, and " +
          "their phases are s/r."
  },
  phaseEstimation: {
    title: "Phase estimation",
    short: "A quantum circuit that measures the phase θ of an eigenvector of an operation U, to m binary digits.",
    long: "It uses the same structure as Shor's circuit: Hadamards on m counting qubits, controlled-U^(2^j) gates that kick the turn " +
          "θ·2^j back onto counting qubit j, and an inverse QFT that reads the resulting wave as the number y ≈ θ·2^m."
  },
  factoring: {
    title: "Factoring",
    short: "Splitting a number into its prime factors: 143 → 11 × 13.",
    long: "For small numbers you can simply try dividing by 2, 3, 5, … (trial division). The number of " +
          "tries grows with √n, so for a 2048-bit n it is around 2^1024 ≈ 10^308 divisions, far beyond any " +
          "computer. Better classical methods exist, but all known ones still take super-polynomial time. " +
          "Shor's algorithm factors in polynomial time on a quantum computer.",
  },
};
