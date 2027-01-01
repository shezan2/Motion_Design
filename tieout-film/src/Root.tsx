import { Composition } from "remotion";
import film from "./film.json";
import { Film } from "./Film";
export const Root = () => <Composition id="Film" component={Film} width={1920} height={1080} fps={film.fps} durationInFrames={Math.round(film.duration * film.fps)} defaultProps={{ audio: true }} />;
