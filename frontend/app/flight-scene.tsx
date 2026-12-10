"use client";

import { Canvas, useFrame, useLoader, useThree } from "@react-three/fiber";
import { Component, Suspense, useEffect, useMemo, useRef, type ReactNode } from "react";
import { AnimationClip, AnimationMixer, Group, Mesh, MeshStandardMaterial, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

type Props = { onReady: (ready: boolean) => void; onFailure: (failed: boolean) => void };

const routes = [
  { height: .29, depth: 1, offset: .12, duration: 10.5, heading: 1, scale: .54 },
  { height: -.23, depth: 0, offset: .17, duration: 12.8, heading: -1, scale: .45 },
  { height: .32, depth: -5, offset: .58, duration: 19, heading: -1, scale: .17 },
  { height: .35, depth: -7, offset: .52, duration: 20, heading: -1, scale: .13 },
  { height: .30, depth: -8, offset: .42, duration: 18, heading: 1, scale: .105 },
];

class FlightBoundary extends Component<{ children: ReactNode; fallback: () => void }, { broken: boolean }> {
  state = { broken: false };
  static getDerivedStateFromError() { return { broken: true }; }
  componentDidCatch() { this.props.fallback(); }
  render() { return this.state.broken ? null : this.props.children; }
}

function Flock({ onReady }: Pick<Props, "onReady">) {
  const asset = useLoader(GLTFLoader, "/flight/bee-eater.glb");
  const viewport = useThree(state => state.viewport);
  const nodes = useRef<(Group | null)[]>([]);
  const pointer = useRef({x: 0, y: 0});
  const elapsed = useRef(0);
  const target = useMemo(() => new Vector3(), []);
  const wingbeat = useRef(0);
  const birds = useMemo(() => routes.map(() => {
    const object = asset.scene.clone(true);
    object.traverse(child => {
      if (child instanceof Mesh && child.material instanceof MeshStandardMaterial) {
        child.material = child.material.clone();
        child.material.roughness = .84;
      }
    });
    return { object, mixer: new AnimationMixer(object) };
  }), [asset]);

  useEffect(() => {
    const tracks = asset.animations.flatMap(clip => clip.tracks);
    if (!tracks.length) throw new Error("The flight asset is missing its wingbeat animation.");
    const clip = new AnimationClip("Wingbeat", -1, tracks);
    wingbeat.current = clip.duration;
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
    elapsed.current += Math.min(timeStep, .05);
    const mobile = viewport.aspect < .9;
    const now = elapsed.current;
    routes.forEach((route, i) => {
      const node = nodes.current[i];
      if (!node) return;
      const progress = (now / route.duration + route.offset) % 1;
      const arc = progress * Math.PI;
      const lateral = (progress * 1.55 - .775) * route.heading;
      const altitude = route.height + Math.sin(arc) * .075 + Math.sin(arc * 3 + i) * .022;
      const depth = route.depth + Math.cos(arc + i * .65) * 1.4;
      const parallax = i < 2 ? .18 : .065;
      const x = lateral * viewport.width + pointer.current.x * parallax;
      const y = (altitude + (mobile ? .025 : 0)) * viewport.height + pointer.current.y * parallax;
      node.position.set(x, y, depth);
      node.scale.setScalar(route.scale * Math.min(1.27, viewport.height / 10) * (mobile ? .64 : 1)
        * (1 + Math.cos(arc+i*.65)*.1));
      target.set(x - route.heading * 1.55 * viewport.width,
        y - (Math.cos(arc) * .075 + 3 * Math.cos(arc * 3 + i) * .022) * Math.PI * viewport.height,
        depth + Math.sin(arc+i*.65)*.88);
      node.lookAt(target);
      node.rotateZ(route.heading * Math.sin(arc * 2 + i) * .24);
      const strokes = i < 2 ? 4 : 3;
      const flappingTime = strokes / 4.8;
      const beat = (now + i * .47) % (flappingTime + .42 + i * .11);
      const clip = wingbeat.current;
      if (clip) birds[i].mixer.setTime(beat < flappingTime ? (beat * 4.8 % 1) * clip : 0);
    });
  });

  return birds.map(({object}, i) => <group key={i} ref={node => { nodes.current[i] = node; }}><primitive object={object} /></group>);
}

export default function FlightScene(props: Props) {
  return (
    <FlightBoundary fallback={() => props.onFailure(true)}>
      <Canvas orthographic camera={{ position: [0, 0, 25], near: .1, far: 90, zoom: 72 }}
        dpr={[1, 1.5]} frameloop="always"
        gl={{alpha: true, powerPreference: "low-power"}} onCreated={({gl}) => {
          gl.domElement.addEventListener("webglcontextlost", () => props.onFailure(true), {once: true});
        }}>
        <hemisphereLight args={["#edf6ff", "#acaa8f", 1.65]} />
        <directionalLight color="#fff4e2" position={[-4, 7, 6]} intensity={1.35} />
        <Suspense fallback={null}><Flock onReady={props.onReady} /></Suspense>
      </Canvas>
    </FlightBoundary>
  );
}
