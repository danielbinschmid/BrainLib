<template>
    <div>
        <v-fade-transition>
            <div class="overlay-background" v-show="activePlot != null"></div>
        </v-fade-transition>
        <div
            class="overlay"
            :style="activePlot == null ? 'pointer-events: none' : ''"
        >
            <v-navigation-drawer
                hide-overlay
                stateless
                :value="activePlot != null"
                :width="350"
            >
                <compute-plot-form
                    @compute="emitAddPlot"
                    @update="updatePlot"
                    :isInSidebar="true"
                    :initialPlot="activePlot"
                />
            </v-navigation-drawer>
            <v-fade-transition>
                <div v-show="activePlot != null" class="overlay-content">
                    <v-card
                        :ripple="false"
                        style="width: 75%"
                        v-if="activePlot != null"
                        @click.stop
                    >
                        <v-card-title class="text-h5 accent white--text">
                            <v-tooltip top>
                                <template v-slot:activator="{ on, attrs }">
                                    <span
                                        class="card-title-flex-box"
                                        v-bind="attrs"
                                        v-on="on"
                                        >{{ activePlot.name }}</span
                                    >
                                </template>
                                <span>{{ activePlot.name }}</span>
                            </v-tooltip>

                            <v-btn icon @click="closeEditView" color="white">
                                <v-icon>mdi-close-thick</v-icon>
                            </v-btn>
                        </v-card-title>

                        <plot-renderer
                            :plot="activePlot"
                            :cachedSeries="activePlot.cachedSeries"
                            :loaded="loadPlot"
                            @cacheSeries="cacheSeries"
                        />
                    </v-card>
                </div>
            </v-fade-transition>
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import ComputePlotForm from "./ComputePlotForm.vue";
import { Plot } from "../../data/Plot";
import PlotRenderer from "./PlotRenderer.vue";
import { updatePlot, getPlot} from "../../api";
import * as api from "../../data/api";

/**
 * Main component for editing plots on the Web UI.
 */
@Component({
    name: "PlotEditView",
    components: {
        PlotRenderer,
        ComputePlotForm,
    },
})
export default class PlotEditView extends Vue {
    /**
     * Active plot, which is shown in the edit view.
     */
    @Prop({ type: Object })
    activePlot!: Plot;

    /**
     * Event closes the plots edit view.
     */
    closeEditView(): void {
        this.$emit("closePlot");
    }   

    @Prop()
    private loadPlotParent!: boolean;

    @Watch("loadPlotParent")
    private load(): void {
        if (this.loadPlotParent) {
            this.loadPlot = true;
        }else {
            this.loadPlot = false;
        }
    }
    private loadPlot = false;

    private cacheSeries(cachedSeries: any): void {
        this.loadPlot = false;
        this.$emit("update:cachedSeries", cachedSeries);
    }

    /**
     * Updates existing active plot with PlotInput.
     */
    private async updatePlot(plotInput: api.PlotInput): Promise<void> {
        if (this.activePlot != undefined) {
            await updatePlot(this.activePlot.id, plotInput);
            this.$emit("update", this.activePlot.id);
        } else {
            this.$notifications.showNotification({
                icon: "mdi-delete",
                color: "warning",
                text: `Plot is missing and could not be updated.`,
                timeout: 10000,
                buttons: [
                    {
                        icon: "mdi-undo",
                        text: "Undo",
                        key: "undo",
                    },
                ],
            });
        }
    }

    /**
     * Propagates addPlot emit.
     */
    private async emitAddPlot(plotInput: api.PlotInput): Promise<void> {
        this.$emit("compute", plotInput);
    }
}
</script>

<style>
.overlay,
.overlay-background {
    position: fixed;
    width: 100%;
    height: calc(100vh - 64px);
    top: 64px;
    left: 0;
}
.overlay {
    display: flex;
}
.overlay-content {
    display: flex;
    flex-grow: 1;
    justify-content: center;
    align-items: center;
}
.overlay-background {
    background-color: rgba(0, 0, 0, 0.5);
}

.card-title-flex-box {
    flex: 1 0 0px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>
