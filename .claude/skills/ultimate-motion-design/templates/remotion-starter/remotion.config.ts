import {Config} from '@remotion/cli/config';

// Deterministic, reproducible output. Frames are a pure function of the frame number.
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setPixelFormat('yuv420p');
Config.setCodec('h264');
Config.setOverwriteOutput(false); // never overwrite a review file by accident; delete it or pick a new name
