OPEN "I", #1, "Transfer:input12-2.txt"

DIM counts(5)
WHILE NOT EOF(1)
  curr$=INPUT$(1,1)
  IF ASC(curr$) = 13 THEN SkipLoop

  v=0
  CALL getval(curr$, v)
  counts(v) = counts(v) + 1
SkipLoop:
WEND
CLOSE #1

pathlen = 6*counts(0)
FOR ndx = 1 TO 5
  pathlen = pathlen+5+(6*(counts(ndx)-1))
NEXT ndx

PRINT "pathlen=";pathlen

END

SUB getval(character$, V) STATIC
  IF character$ = "r" THEN V = 0
  IF character$ = "o" THEN V = 1
  IF character$ = "y" THEN V = 2
  IF character$ = "g" THEN V = 3
  IF character$ = "b" THEN V = 4
  IF character$ = "v" THEN V = 5
END SUB

