<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                v-if="isVisible"
                @click.stop="$emit('update:minimized', !plot.minimized)"
            >
                <v-card-title>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                class="card-title-flex-box"
                                v-bind="attrs"
                                v-on="on"
                                >{{ plot.name }}</span
                            >
                        </template>
                        <span v-if="!plot.minimized">{{ "Minimize" }}</span>
                        <span v-if="plot.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                v-bind="attrs"
                                v-on="on"
                            >
                                <v-btn icon color="accent">
                                    <v-icon v-show="!plot.minimized"
                                        >mdi-window-minimize</v-icon
                                    >
                                    <v-icon v-show="plot.minimized"
                                        >mdi-window-maximize</v-icon
                                    >
                                </v-btn>
                            </span>
                        </template>
                        <span v-if="!plot.minimized">{{ "Minimize" }}</span>
                        <span v-if="plot.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>

                    <v-dialog v-model="deleteDialog" persistent max-width="290">
                        <template v-slot:activator="{ on: dialog, attrs }">
                            <v-tooltip top>
                                <template v-slot:activator="{ on: tooltip }">
                                    <v-btn
                                        icon
                                        color="accent"
                                        v-bind="attrs"
                                        v-on="{ ...tooltip, ...dialog }"
                                    >
                                        <v-icon>
                                            mdi-close-thick
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span> {{ "Delete " + plot.name }} </span>
                            </v-tooltip>
                        </template>
                        <v-card>
                            <br />
                            <br />
                            <v-card-text class="text-center"
                                >Are you sure that you want to
                                <b>delete</b> this <b>plot</b>?</v-card-text
                            >
                            <v-card-actions>
                                <v-spacer></v-spacer>
                                <v-btn
                                    color="grey"
                                    text
                                    @click="deleteDialog = false"
                                    @click.stop="$emit('deletePlot', plot)"
                                    :isVisible="false"
                                >
                                    Delete
                                </v-btn>
                                <v-btn
                                    color="accent"
                                    text
                                    @click="deleteDialog = false"
                                >
                                    Cancel
                                </v-btn>
                            </v-card-actions>
                        </v-card>
                    </v-dialog>
                </v-card-title>
                <v-expand-transition>
                    <div
                        v-show="!plot.minimized"
                        @click.stop="$emit('selectPlot', plot)"
                    >
                        <div class="plot-no-events">
                            <plot-renderer :plotType="plot.type" />
                        </div>
                    </div>
                </v-expand-transition>
            </v-card>
        </v-expand-transition>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import PlotRenderer from "./PlotRenderer.vue";
import { IPlot } from "@/data/Plot";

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
     * Defines the visibility of the card.
     */
    @Prop({ type: Boolean })
    isVisible!: boolean;

    /**
     * The plot, which should be rendered in the card.
     */
    @Prop({ type: Object })
    plot!: IPlot;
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
