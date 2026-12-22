# FreeLab Script Suite

## Document tabs in dark mode

Follow FontLab's tab layout. Keep the close button at the left and reserve the title from pixel 18 onward. The button brightens from #8c8c8c to #d4d4d4 on hover. While pressed, the mark shrinks to 80% on a rounded #58585a square. Leave the tab underline unchanged.

The December 22 review showed two crosses about five pixels apart. When *Tabs cannot be undocked* is enabled, Tab Docking handles the click and the dark mode effect draws the button. Clear the underlying hover mark before painting and keep the fallback label hidden. A normal tab retains FontLab's fade. The *Sketchboard* stays open. The follow-up in FontLab confirmed that the overlapping marks were gone.

The offscreen regression in *tests/render_tab_cross.py* compares the same tab with and without an underlying hover button. Both inputs must produce identical pixels at 100%, 125%, 150%, and 200%, including when the tab is partly scrolled away. Check the first pixel of the title and the underline separately. This test uses Qt 6 with synthetic tabs. FontLab 7 uses PythonQt and Qt 5.
