<template>
    <g :class="{'error-connection': isErrorConnection }">
        <connection-view :x1="d.x1" :y1="d.y1" :x2="d.x2" :y2="d.y2" :state="state" :connection="connection"></connection-view>
        <circle 
            v-if="hasCircle"
            :cx="transformX((d.x1 + d.x2)/2)" 
            :cy="transformY((d.y1 + d.y2)/2)" 
            :r="radius"
            :fill="circleFill"
            @click="onCircleClick()"
            style="pointer-events:all !important"
        />
        <svg 
            v-if="hasCircle"
            :width="1.4 * radius" 
            :height="1.4 * radius" 
            fill="currentColor" 
            class="bi bi-arrows-angle-contract" 
            viewBox="0 0 16 16"
            :x="transformX((d.x1 + d.x2)/2) - radius * 0.7"
            :y="transformY((d.y1 + d.y2)/2) - radius * 0.7"
        >
            <svg v-if="isMerge" viewBox="0 0 24 24" fill="#FFFFFF"><path d="M0 0h24v24H0V0z" fill="none"/><path d="M17 20.41L18.41 19 15 15.59 13.59 17 17 20.41zM7.5 8H11v5.59L5.59 19 7 20.41l6-6V8h3.5L12 3.5 7.5 8z"/></svg>
            <svg v-if="isSplit" viewBox="0 0 24 24" fill="#FFFFFF"><path d="M0 0h24v24H0V0z" fill="none"/><path d="M14 4l2.29 2.29-2.88 2.88 1.42 1.42 2.88-2.88L20 10V4h-6zm-4 0H4v6l2.29-2.29 4.71 4.7V20h2v-8.41l-5.29-5.3L10 4z"/></svg>
        </svg>
    </g>
</template>

<script lang="ts">
import { Component, Inject, InjectReactive, Prop, Vue, Watch } from "vue-property-decorator";
import { ResizeObserver as ResizeObserverPolyfill } from "@juggle/resize-observer";
import { Components, ViewPlugin } from "@baklavajs/plugin-renderer-vue";
import { TemporaryConnectionState } from "./connection";
import resolveDom, { IResolvedDomElements } from "./domResolver";
import { ConnectionType } from "@/data/ConnectionData";
const ResizeObserver = (window as any).ResizeObserver || ResizeObserverPolyfill;
@Component({
    components: {
        "connection-view": Components.Connection
    }
})
export default class ConnectionWrapper extends Vue {

    @Prop({ type: Object })
    connection!: any;

    d = { x1: 0, y1: 0, x2: 0, y2: 0 };

    private resizeObserver!: ResizeObserverPolyfill;

    get state() {
        return this.connection.isInDanger ?
            TemporaryConnectionState.FORBIDDEN :
            TemporaryConnectionState.NONE;
    }

    @Inject("plugin")
    plugin!: ViewPlugin;

    @InjectReactive()
    connectionConnectionTypes!: Map<string, ConnectionType>

    @InjectReactive()
    errorConnections!: Set<string>

    private connectionType: ConnectionType = ConnectionType.NO_SPLIT;

    private isErrorConnection: boolean = false;

    async mounted() {
        await this.$nextTick();
        this.updateCoords();
        this.circleStateUpdated();
    }

    beforeDestroy() {
        this.resizeObserver.disconnect();
    }

    @Watch("connection.from.parent.position", { deep: true })
    @Watch("connection.to.parent.position", { deep: true })
    updateCoords() {
        const from = resolveDom(this.connection.from);
        const to = resolveDom(this.connection.to);
        if (from.node && to.node) {
            if (!this.resizeObserver) {
                this.resizeObserver = new ResizeObserver(() => { this.updateCoords(); });
                this.resizeObserver.observe(from.node);
                this.resizeObserver.observe(to.node);
            }
        }
        const [x1, y1] = this.getPortCoordinates(from);
        const [x2, y2] = this.getPortCoordinates(to);
        this.d = { x1, y1, x2, y2 };
    }

    private getPortCoordinates(resolved: IResolvedDomElements): [number, number] {
        if (resolved.node && resolved.interface && resolved.port) {
            return [
                resolved.node.offsetLeft + resolved.interface.offsetLeft + resolved.port.offsetLeft + resolved.port.clientWidth / 2,
                resolved.node.offsetTop + resolved.interface.offsetTop + resolved.port.offsetTop + resolved.port.clientHeight / 2
            ];
        } else {
            return [0, 0];
        }
    }

    transformX(x: number) {
        return (x + this.plugin.panning.x) * this.plugin.scaling;
    }

    transformY(y: number) {
        return (y + this.plugin.panning.y) * this.plugin.scaling;
    }

    private onCircleClick(): void {
        switch (this.connectionType) {
            case ConnectionType.SPLIT: {
                this.connectionType = ConnectionType.MERGE;
                break;
            }
            case ConnectionType.MERGE: {
                this.connectionType = ConnectionType.NO_SPLIT;
                break;
            }
            case ConnectionType.NO_SPLIT: {
                this.connectionType = ConnectionType.SPLIT;
                break;
            }
        }
        this.connectionConnectionTypes.set(this.connection.id, this.connectionType);
    }

    private circleStateUpdated(): void {
        this.connectionType = this.connectionConnectionTypes.get(this.connection.id) ?? ConnectionType.NO_SPLIT;
    }

    @Watch("errorConnections", { deep: true })
    private errorConnectionsChanged(): void {
        this.isErrorConnection = this.errorConnections.has(this.connection.id);
    }

    private get circleFill(): string {
        if (this.connectionType == ConnectionType.NO_SPLIT) {
            return "var(--v-contrast-base)";
        } else {
            return "var(--v-accent-base)";
        }
    }

    private get hasCircle(): boolean {
        return this.connection.from.parent.type == "OutputAdapter" && this.connection.to.parent.type == "InputAdapter"
    }

    private get isSplit(): boolean {
        return this.connectionType == ConnectionType.SPLIT;
    }

    private get isMerge(): boolean {
        return this.connectionType == ConnectionType.MERGE;
    }

    get radius(): number {
        return 13 * this.plugin.scaling;
    }
}

</script>