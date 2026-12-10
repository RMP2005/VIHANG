"use client";

import { Canvas, useLoader, useThree } from "@react-three/fiber";
import { Component, Suspense, useEffect, type ReactNode } from "react";
import { Mesh } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import type { Viewpoint } from "./preview";

type Props = { viewpoint: Viewpoint; onReady: () => void; onError: () => void };

type Coordinates = [number, number, number];

const shots: Record<Viewpoint, { position: Coordinates; target: Coordinates }> = {
  Stream: { position: [10.7, 5.1, 16.7], target: [0.2, 1.2, -7.8] },
  Clearing: { position: [15, 5, 10], target: [5, 0.9, -2] },
  Canopy: { position: [5, 5.8, 8], target: [-2, 6.7, -9] },
};

class SceneBoundary extends Component<{ children: ReactNode; onError: () => void }, { broken: boolean }> {
  state = { broken: false };
  static getDerivedStateFromError() { return { broken: true }; }
  componentDidCatch() { this.props.onError(); }
  render() { return this.state.broken ? null : this.props.children; }
}

function Landscape({ viewpoint, onReady }: Pick<Props, "viewpoint" | "onReady">) {
  const environment = useLoader(GLTFLoader, "/habitat/woodland.glb", loader => loader.setMeshoptDecoder(MeshoptDecoder));
  const { camera, invalidate } = useThree();
  useEffect(() => {
    const shot = shots[viewpoint];
    camera.position.set(...shot.position);
    camera.lookAt(...shot.target);
    invalidate();
  }, [camera, invalidate, viewpoint]);
  useEffect(() => { onReady(); }, [onReady]);
  useEffect(() => {
    environment.scene.traverse(object => {
      if (object instanceof Mesh) {
        object.castShadow = true;
        object.receiveShadow = true;
      }
    });
    invalidate();
  }, [environment, invalidate]);
  return <primitive object={environment.scene} />;
}

export default function Woodland(props: Props) {
  return (
    <SceneBoundary onError={props.onError}>
      <Canvas aria-label={`Woodland scene from the ${props.viewpoint.toLowerCase()} viewpoint`}
        camera={{ fov: 36, near: 0.1, far: 115 }} dpr={[1, 1.5]} frameloop="demand" shadows="percentage"
        gl={{ powerPreference: "low-power" }} onCreated={({ gl }) => {
          gl.domElement.addEventListener("webglcontextlost", props.onError, { once: true });
        }}>
        <color attach="background" args={["#879987"]} />
        <fog attach="fog" args={["#879987", 25, 64]} />
        <hemisphereLight args={["#e2ebef", "#75674d", 1.7]} />
        <directionalLight position={[-10, 18, 9]} intensity={1.95} color="#ffdfad" castShadow
          shadow-camera-left={-24} shadow-camera-right={24} shadow-camera-top={24} shadow-camera-bottom={-24}
          shadow-normalBias={0.06} shadow-mapSize-width={1024} shadow-mapSize-height={1024} />
        <Suspense fallback={null}><Landscape viewpoint={props.viewpoint} onReady={props.onReady} /></Suspense>
      </Canvas>
    </SceneBoundary>
  );
}
