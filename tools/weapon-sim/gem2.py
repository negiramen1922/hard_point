from gem import gem,best
import sys
for dry in (5,6):
  for regen in (.1,.08,.07):
    for rgW in (.4,.25):
      k={'dry':dry,'regen':regen,'rgW':rgW};d=gem(0,0,dump=True,**k);b=best(**k)
      print(f"dry{dry} regen{regen} wait{rgW}: dump {d[0]:6.0f} | burst H{b[1]} L{b[2]} {b[0][0]:6.0f} up{b[0][1]*100:3.0f}% gap{b[0][2]:.2f}")
