(* Lab 6: SHA-1 with RSA and MD6-512 with ElGamal. *)
SetDirectory[DirectoryName[$InputFileName]];
Get["inputs.wl"];
Get["md6.wl"];
replay = True;
e = 65537;
If[!replay,
  While[True,
    u = RandomPrime[{2^1535, 2^1536 - 1}];
    v = RandomPrime[{2^1535, 2^1536 - 1}];
    If[u != v && IntegerLength[u v, 2] >= 3072 &&
      CoprimeQ[e, (u - 1)(v - 1)], Break[]]];
  x = RandomInteger[{2, p - 2}];
  k = RandomInteger[{2, p - 2}];
  While[!CoprimeQ[k, p - 1], k = RandomInteger[{2, p - 2}]]
];
bytes = BinaryReadList["message.txt", "Byte"];
hex[digits_] := StringJoin[IntegerString[#, 16, 2] & /@ digits];
show[name_, value_] := Print[name, " = ", value];
If[hex[md6Digest[{}]] =!=
   "6b7f33821a2c060ecdd81aefddea2fd3c4720270e18654f4cb08ece49ccb469f8beeee7c831206bd577f9f2630d9177979203a9489e47e04df4e6deaa0f8e0c0",
   Print["MD6 known-answer check failed."]; Abort[]];

(* Task 2: RSA. *)
n = u v;
phi = (u - 1)(v - 1);
If[!PrimeQ[u] || !PrimeQ[v] || u == v || IntegerLength[n, 2] < 3072 ||
  !CoprimeQ[e, phi], Abort[]];
d = PowerMod[e, -1, phi];
shaHex = Hash[ByteArray[bytes], "SHA1", "HexString"];
hRSA = FromDigits[shaHex, 16];
signature = PowerMod[hRSA, d, n];
recovered = PowerMod[signature, e, n];
show["Message bytes", Length[bytes]];
show["RSA modulus bits", IntegerLength[n, 2]];
show["SHA-1 hex", shaHex]; show["SHA-1 decimal", hRSA];
show["RSA n", n]; show["RSA e", e]; show["RSA d", d];
show["RSA signature", signature]; show["RSA recovered integer", recovered];
show["RSA valid", recovered == hRSA];

(* Task 3: ElGamal. *)
If[!PrimeQ[p] || !CoprimeQ[k, p - 1], Abort[]];
y = PowerMod[g, x, p];
md6Hex = hex[md6Digest[bytes]];
hEG = FromDigits[md6Hex, 16];
r = PowerMod[g, k, p];
kInverse = PowerMod[k, -1, p - 1];
s = Mod[(hEG - x r) kInverse, p - 1];
lhs = PowerMod[g, hEG, p];
rhs = Mod[PowerMod[y, r, p] PowerMod[r, s, p], p];
show["MD6-512 hex", md6Hex]; show["MD6-512 decimal", hEG];
show["ElGamal y", y]; show["Nonce inverse", kInverse];
show["ElGamal r", r]; show["ElGamal s", s];
show["Left verification residue", lhs]; show["Right verification residue", rhs];
show["ElGamal valid", 0 < r < p && 0 <= s < p - 1 && lhs == rhs];

(* Change one byte and verify the original signatures again. *)
changed = ReplacePart[bytes, 1 -> BitXor[First[bytes], 1]];
changedRSA = Hash[ByteArray[changed], "SHA1", "Integer"];
changedEG = FromDigits[md6Digest[changed], 256];
show["RSA valid after a change", recovered == changedRSA];
show["ElGamal valid after a change", PowerMod[g, changedEG, p] == rhs];
