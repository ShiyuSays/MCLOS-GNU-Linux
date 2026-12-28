#!/bin/sh
for p in /sys/devices/system/cpu/cpufreq/policy*; do
 if grep -qw schedutil "$p/scaling_available_governors" 2>/dev/null; then
   echo schedutil > "$p/scaling_governor"
   if [ -w "$p/schedutil/rate_limit_us" ]; then echo 1000 > "$p/schedutil/rate_limit_us"; fi
 fi
done
for q in /sys/block/mmcblk[0-9]/queue; do
 [ -d "$q" ] || continue
 echo 256 > "$q/read_ahead_kb"
 if grep -qw mq-deadline "$q/scheduler"; then echo mq-deadline > "$q/scheduler"; fi
done
exit 0
