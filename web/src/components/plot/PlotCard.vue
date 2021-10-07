<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                @click.stop="$emit('update:minimized', !plot.minimized)"
            >
                <v-card-title>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                class="card-title-flex-box"
                                v-bind="attrs"
                                v-on="on"
                                >{{ plot.name }}
                            </span>
                        </template>

                        <span v-if="!plot.minimized">{{ "Minimize" }}</span>
                        <span v-if="plot.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>

                    <v-tooltip top
                    v-if="plot.minimized">
                        <template v-slot:activator="{ on, attrs }">
                            <span v-bind="attrs" v-on="on">
                                <v-btn
                                    icon
                                    color="accent"
                                    @click="pressLoad"
                                >
                                    <v-icon>mdi-cached</v-icon>
                                </v-btn>
                            </span>
                        </template>
                        <span> {{ "Load " + plot.name }} </span>
                    </v-tooltip>

                    <v-tooltip top
                    v-if="!plot.minimized">
                        <template v-slot:activator="{ on, attrs }">
                            <span v-bind="attrs" v-on="on">
                                <v-btn icon color="accent">
                                    <v-icon
                                        >mdi-window-minimize</v-icon
                                    >
                                </v-btn>
                            </span>
                        </template>
                        <span v-if="!plot.minimized">{{ "Minimize" }}</span>
                        <span v-if="plot.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <v-btn
                                icon
                                color="accent"
                                v-bind="attrs"
                                v-on="on"
                                @click="$emit('deletePlot', plot)"
                            >
                                <v-icon> mdi-close-thick </v-icon>
                            </v-btn>
                        </template>
                        <span> {{ "Delete " + plot.name }} </span>
                    </v-tooltip>
                </v-card-title>
                <v-expand-transition>
                    <div v-show="!plot.minimized" @click.stop="selectPlot">
                        <div class="plot-no-events">
                            <plot-renderer
                                :plot="plot"
                                :loaded="loadPlot"
                                @cacheSeries="cacheSeries"
                            />
                        </div>
                    </div>
                </v-expand-transition>
            </v-card>
        </v-expand-transition>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import PlotRenderer from "./PlotRenderer.vue";
import { Plot } from "../../data/Plot";
import * as api from "../../data/api";

/**
 * Component of the plot cards for the Web UI.
 */
@Component({
    name: "PlotCard",
    components: {
        PlotRenderer,
    },
})
export default class PlotCard extends Vue {
    private deleteDialog = false;

    /**
     * The plot, which should be rendered in the card.
     */
    @Prop({ type: Object })
    plot!: Plot;

    private loadPlot = false;

    private pressLoad(): void {
        this.loadPlot = true;
    }
    private cacheSeries(cachedSeries: any): void {
        this.loadPlot = false;
        this.$emit("update:cachedSeries", cachedSeries);
    }

    private selectPlot(): void {
        this.$emit("selectPlot", this.plot);
    }
}
</script>
<style>
.plot-no-events {
    cursor: not-allowed;
    pointer-events: none;
}
.card-title-flex-box {
    flex: 1 0 0px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>
