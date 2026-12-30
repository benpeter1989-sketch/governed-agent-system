#!/usr/bin/env python3
import sys
t=sys.argv[1] if len(sys.argv)>1 else ""
print("\n".join(sorted({t,t.lower(),t.upper(),t.title(),t.replace("-","_"),t.replace("_","-")})))
