import React from "react";
import { Composition } from "remotion";
import { AbleArcherVideo } from "./videos/able-archer-83/Video";
import CH from "./videos/able-archer-83/chapters.json";
const DUR = (CH as unknown as { duration: number }).duration;
export const Root: React.FC = () => (
  <Composition id="AbleArcher" component={AbleArcherVideo} width={1080} height={1920}
    fps={30} durationInFrames={Math.ceil(DUR * 30)} />
);
