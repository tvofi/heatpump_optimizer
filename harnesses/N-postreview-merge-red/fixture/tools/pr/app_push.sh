#!/bin/bash
# a pusher whose recarry verdict never skips the grade
recarry_verdict() {
  RV_WHY="a recarry always runs prepr --self-test on the merged tree"; return 1
}
