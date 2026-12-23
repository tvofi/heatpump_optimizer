// card behaviour candidates: run with tree root
import { load } from "./h_cardload.mjs";
const { context: c } = await load(process.argv[2]); const G = (n) => c.__get(n);
console.log("overlap:", G("quietOverlapProblem")("10:00-12:00", "11:00-13:00", ""));
console.log("SETUP_W", G("SETUP_W"), "port diameter px at 360/560 px drawing:", [360, 560].map((w) => (32 * w / G("SETUP_W")).toFixed(1)), "target floor", G("TARGET_MIN_PX"), G("TARGET_MIN_PX_COARSE"));
process.exit(0);
