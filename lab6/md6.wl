(* Unkeyed, byte-aligned MD6-512 in parallel tree mode. *)
md6Compress[chunk_, level_, index_, final_] := Module[
  {mask = 2^64 - 1, qWords, node, control, words, rc, word, i,
   rs = {10,5,13,10,11,12,2,7,14,15,7,13,11,7,6,12},
   ls = {11,24,9,16,15,9,27,15,6,2,29,8,15,5,31,9}},
  qWords = IntegerDigits[
    Floor[Sqrt[6 * 2^1920]] - 2 * 2^960, 2^64, 15];
  node = level * 2^56 + index;
  control = 168 * 2^48 + 64 * 2^40 + Boole[final] * 2^36 +
    8 (512 - Length[chunk]) * 2^20 + 512;
  words = Join[qWords, ConstantArray[0, 8], {node, control},
    FromDigits[#, 256] & /@ Partition[PadRight[chunk, 512], 8],
    ConstantArray[0, 168 * 16]];
  rc = 16^^0123456789abcdef;
  i = 90;
  Do[
    Do[
      word = BitXor[rc, words[[i-89]], words[[i-17]],
        BitAnd[words[[i-18]], words[[i-21]]],
        BitAnd[words[[i-31]], words[[i-67]]]];
      word = BitXor[word, BitShiftRight[word, rs[[j]]]];
      words[[i]] = BitAnd[mask, BitXor[word, BitShiftLeft[word, ls[[j]]]]];
      i++,
      {j, 16}];
    rc = BitAnd[mask, BitXor[BitShiftLeft[rc, 1],
      BitShiftRight[rc, 63], BitAnd[rc, First[qWords]]]],
    {168}];
  Flatten[IntegerDigits[#, 256, 8] & /@ Take[words, -16]]
];

md6Digest[bytes_] := Module[{data = bytes, level = 1, chunks},
  While[True,
    chunks = If[data === {}, {{}}, Table[
      Take[data, {i, Min[i + 511, Length[data]]}],
      {i, 1, Length[data], 512}]];
    If[Length[chunks] == 1,
      Return[Take[md6Compress[First[chunks], level, 0, True], -64]]];
    data = Flatten[MapIndexed[
      md6Compress[#1, level, First[#2] - 1, False] &, chunks]];
    level++
  ]
];
