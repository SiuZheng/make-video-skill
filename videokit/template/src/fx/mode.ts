import {getInputProps} from 'remotion';

// How this render was asked for (scripts/render.mjs passes it as an input prop; a normal render and the
// Studio get the default): a draft (vk.py animatic) has no motion blur, so the quick low-res render for
// checking the pacing is fast.
const props = (typeof window === 'undefined' ? {} : getInputProps()) as {vkDraft?: boolean};
export const DRAFT = Boolean(props.vkDraft);
