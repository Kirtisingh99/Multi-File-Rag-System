import * as React from "react";
import { cn } from "@/lib/utils";

/**
 * A lightweight range slider built on the native input to avoid extra
 * dependencies. Styled to match the dark theme.
 */
const Slider = React.forwardRef<
  HTMLInputElement,
  React.InputHTMLAttributes<HTMLInputElement>
>(({ className, ...props }, ref) => (
  <input
    ref={ref}
    type="range"
    className={cn(
      "h-2 w-full cursor-pointer appearance-none rounded-full bg-secondary accent-primary",
      className
    )}
    {...props}
  />
));
Slider.displayName = "Slider";

export { Slider };
