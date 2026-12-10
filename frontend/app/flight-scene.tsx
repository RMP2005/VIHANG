"use client";

import { Canvas, useFrame, useLoader, useThree } from "@react-three/fiber";
import { Component, Suspense, useEffect, useMemo, useRef, type ReactNode } from "react";
import { AnimationClip, AnimationMixer, Group, Quaternion, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

type Props = { paused: boolean; onReady: (ready: boolean) => void; onFailure: (failed: boolean) => void };

const routes = [
  { lane: -.34, reach: .115, height: .21, depth: 2, phase: -.36, speed: .57, size: .57 },
  { lane: .34, reach: .115, height: -.10, depth: 1, phase: 2.93, speed: .47, size: .48 },
  { lane: .31, reach: .54, height: .27, depth: -4, phase: 3.6, speed: .25, size: .22 },
  { lane: .28, reach: .56, height: .31, depth: -6, phase: 3.81, speed: .25, size: .16 },
  { lane: .35, reach: .54, height: .34, depth: -7, phase: 3.93, speed: .25, size: .13 },
  { lane: -.10, reach: .64, height: .34, depth: -8, phase: .18, speed: .21, size: .13 },
  { lane: -.08, reach: .62, height: .38, depth: -9, phase: .36, speed: .21, size: .11 },
];

class FlightBoundary extends Component<{ children: ReactNode; fallback: () => void }, { broken: boolean }> {
  state = { broken: false };
  static getDerivedStateFromError() { return { broken: true }; }
  componentDidCatch() { this.props.fallback(); }
  render() { return this.state.broken ? null : this.props.children; }
}

function Flock({ paused, onReady }: Pick<Props, "paused" | "onReady">) {
  const asset = useLoader(GLTFLoader, "/flight/bee-eater.glb");
  const viewport = useThree(state => state.viewport);
  const nodes = useRef<(Group | null)[]>([]);
  const pointer = useRef({x: 0, y: 0});
  const elapsed = useRef(0);
  const [forward, direction, rotation] = useMemo(() => [new Vector3(0, 0, -1), new Vector3(), new Quaternion()] as const, []);
  const birds = useMemo(() => routes.map(() => {
    const object = asset.scene.clone(true);
    return { object, mixer: new AnimationMixer(object) };
  }), [asset]);

  useEffect(() => {
    const tracks = asset.animations.flatMap(clip => clip.tracks);
    if (!tracks.length) throw new Error("The flight asset is missing its wingbeat animation.");
    const clip = new AnimationClip("Wingbeat", -1, tracks);
    const active = birds.map(({mixer}, i) => {
      const action = mixer.clipAction(clip).play();
      action.time = i * .084 % clip.duration;
      return action;
    });
    onReady(true);
    return () => {
      active.forEach(action => action.stop());
      birds.forEach(({mixer}) => mixer.uncacheClip(clip));
    };
  }, [asset, birds, onReady]);

  useEffect(() => {
    function aim(event: PointerEvent) {
      pointer.current.x = 2 * event.clientX / innerWidth - 1;
      pointer.current.y = 1 - 2 * event.clientY / innerHeight;
    }
    window.addEventListener("pointermove", aim, {passive: true});
    return () => window.removeEventListener("pointermove", aim);
  }, []);

  useFrame((_, timeStep) => {
    const delta = Math.min(timeStep, .05);
    if (!paused) elapsed.current += delta;
    const mobile = viewport.aspect < .9;
    routes.forEach((route, i) => {
      const node = nodes.current[i];
      if (!node) return;
      const phase = elapsed.current * route.speed + route.phase;
      const x = route.lane + Math.sin(phase) * route.reach;
      const y = (mobile ? route.height + .045 : route.height) + Math.cos(phase * 1.1) * .07;
      const parallax = paused ? 0 : (i < 2 ? .34 : .085);
      node.position.set(x * viewport.width + pointer.current.x * parallax,
        y * viewport.height + pointer.current.y * parallax, route.depth + Math.sin(phase) * 4);
      node.scale.setScalar(route.size * Math.min(1.35, viewport.height / 10) * (mobile ? .69 : 1));
      direction.set(Math.cos(phase) * route.reach * viewport.width, -Math.sin(phase * 1.1) * .22 * viewport.height,
        Math.cos(phase) * 4 + .4).normalize();
      rotation.setFromUnitVectors(forward, direction);
      node.quaternion.copy(rotation);
      node.rotateZ(Math.sin(phase) * .29 + pointer.current.x * parallax);
      const glide = Math.sin(elapsed.current * 1.3 + i * .9) > .59;
      if (!paused) birds[i].mixer.update(delta * (glide ? .35 : 2.13 + i * .045));
    });
  });

  return birds.map(({object}, i) => <group key={i} ref={node => { nodes.current[i] = node; }}><primitive object={object} /></group>);
}

export default function FlightScene(props: Props) {
  return (
    <FlightBoundary fallback={() => props.onFailure(true)}>
      <Canvas orthographic camera={{ position: [0, 0, 25], near: .1, far: 90, zoom: 72 }}
        dpr={[1, 1.5]} frameloop={props.paused ? "never" : "always"}
        gl={{alpha: true, powerPreference: "low-power"}} onCreated={({gl}) => {
          gl.domElement.addEventListener("webglcontextlost", () => props.onFailure(true), {once: true});
        }}>
        <hemisphereLight args={["#edf6ff", "#948b67", 2]} />
        <directionalLight color="#fff3d9" position={[2, 7, 6]} intensity={1.5} />
        <Suspense fallback={null}><Flock paused={props.paused} onReady={props.onReady} /></Suspense>
      </Canvas>
    </FlightBoundary>
  );
}
