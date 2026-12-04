OPEN "I", #1, "Transfer:input12-2.txt"

pathlen=0
prev$="r"
WHILE NOT EOF(1)
  curr$=INPUT$(1,1)
  IF ASC(curr$) = 13 THEN SkipLoop

  d = 0
  CALL getdist(prev$, curr$, d)
  pathlen = pathlen + d
  
  prev$=curr$
SkipLoop:
WEND
CLOSE #1

PRINT "pathlen=";pathlen

END

SUB getdist(start$, finish$, dist) STATIC
  IF start$ = finish$ THEN CaseConst

  startval=0
  CALL getval(start$, startval)
  finishval=0
  CALL getval(finish$, finishval)

  IF finishval < startval THEN CaseWrap
  IF finishval > startval THEN CaseNorm

CaseWrap:
  dist=6-startval+finishval
  GOTO DoneDist
CaseNorm:
  dist=finishval-startval
  GOTO DoneDist
CaseConst:
  dist=6
DoneDist:
END SUB

SUB getval(character$, V) STATIC
  IF character$ = "r" THEN V = 0
  IF character$ = "o" THEN V = 1
  IF character$ = "y" THEN V = 2
  IF character$ = "g" THEN V = 3
  IF character$ = "b" THEN V = 4
  IF character$ = "v" THEN V = 5
END SUB

