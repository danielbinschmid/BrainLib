<template>
    <div>
        <pagination
            title="Plots"
            :items="currentPlots"
            :orderings="plotOrderings"
            :stringify="stringifyPlot"
            :pageSize.sync="plotsPageSize"
        >
            <template v-slot:append-title>
                <v-dialog v-model="configureDialog" persistent max-width="80%">
                    <template v-slot:activator="{ on: dialog, attrs }">
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on: tooltip }">
                                <v-btn
                                    icon
                                    class="ml-2"
                                    color="accent"
                                    v-bind="attrs"
                                    v-on="{ ...tooltip, ...dialog }"
                                >
                                    <v-icon> mdi-plus-circle </v-icon>
                                </v-btn>
                            </template>
                            <span> Configure plot </span>
                        </v-tooltip>
                    </template>
                    <compute-plot-form
                        @compute="addPlot"
                        @cancel="configureDialog = false"
                        :isInSidebar="false"
                    />
                </v-dialog>
            </template>
            <template v-slot:default="{ item }">
                <plot-card
                    :plot="item"
                    @selectPlot="selectPlot"
                    @update:cachedSeries="cacheSeries(item, $event)"
                    @update:minimized="item.minimized = $event"
                    @deletePlot="deletePlot"
                />
            </template>
        </pagination>

        <plot-edit-view
            @update="updatePlot"
            @update:cachedSeries="cacheSeriesActivePlot($event)"
            @compute="addPlot"
            :activePlot="activePlot"
            :loadPlotParent="load"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { Plot } from "../../data/Plot";
import * as api from "../../data/api";
import { getPlots, getPlot, deletePlot, addPlot } from "../../api";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
import Pagination from "../Pagination.vue";

/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
    name: "PlotsLayout",
    components: {
        ComputePlotForm,
        PlotCard,
        PlotEditView,
        Pagination,
    },
})
export default class PlotsLayout extends Vue {
    private selectPlot(plot: Plot, cachedSeries: any): void {
        this.activePlot = plot;
    }

    private cacheSeries(plot: Plot, cachedSeries: any) {
        this.load = false
        plot.cachedSeries = cachedSeries;
        this.cachedSeriesDict[plot.id] = cachedSeries;
    }

    private cacheSeriesActivePlot(cachedSeries: any) {
        this.load = false
        if (this.activePlot) {
            this.cachedSeriesDict[this.activePlot.id] = cachedSeries;
            this.loadPlots();
        }
    }

    private cachedSeriesDict: { [plotId: string]: any } = {};
    /**
     * All plots
     */
    private plots: Plot[] = [];

    /**
     * Non-deleted plots
     */
    private get currentPlots(): Plot[] {
        const plotsToDelete = this.$store.state.plotsToDelete as Record<
            string,
            any
        >;
        return this.plots.filter((plot) => !plotsToDelete[plot.id]);
    }

    /**
     * Currently selected plot
     */
    private activePlot: Plot | null = null;

    private readonly plotOrderings = [
        {
            name: "Last updated",
            order: (items: Plot[]) => items,
        },
        {
            name: "Id",
            order: (items: Plot[]) =>
                items.sort((a, b) => a.name.localeCompare(b.name)),
        },
    ];

    /**
     * Controls the configure dialog
     */
    private configureDialog = false;

    /**
     * Adds a new plot to the data.
     *
     * @param plot id, executionID, type and data of plot to create
     */
    private async addPlot(plotInput: api.PlotInput): Promise<void> {
        await addPlot(plotInput);
        await this.loadPlots();
        this.configureDialog = false;
    }

    /**
     * Deletes the specified plot.
     */
    private async deletePlot(plot: api.Plot): Promise<void> {
        this.$store.commit("addPlotToDelete", plot.id);
        const store = this.$store;

        this.$notifications.showNotification({
            icon: "mdi-delete",
            color: "warning",
            text: `Deleted plot ${plot.name}`,
            timeout: 10000,
            buttons: [
                {
                    icon: "mdi-undo",
                    text: "Undo",
                    key: "undo",
                },
            ],
            async onClose(action: string): Promise<void> {
                if (action == "undo") {
                    store.commit("removePlotToDelete", plot.id);
                } else {
                    await deletePlot(plot.id);
                }
            },
        });
    }

    /**
     * Load all plots into the Web-UI.
     */
    private async loadPlots(): Promise<void> {
        this.plots = ((await getPlots()) ?? []).map((plot) => ({
            ...plot,
            minimized: true,
            loaded: false,
        }));
        this.assignCachedSeriesToPlots()
    }

    private assignCachedSeriesToPlots(): void  {
        for (let plot of this.plots) {
            if (this.cachedSeriesDict[plot.id]) {
                plot.cachedSeries = this.cachedSeriesDict[plot.id];
                plot.minimized = false;
            }
        }
    }
    private load = false;

    private async updatePlot(id: string): Promise<void> {
        const updatedPlot = await getPlot(id);
        if (updatedPlot) {
            this.cachedSeriesDict[id] = undefined;
            this.activePlot = {
                ...updatedPlot,
                minimized: true,
                loaded: false,
            }
            await this.loadPlots();
            this.load = true;
        }else{
            this.$notifications.showError("Plot ID for plot lost during updating plot, please reload page")
        }
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.loadPlots();
    }

    /**
     * Stringifies a plot
     */
    private stringifyPlot(plot: Plot): string {
        return plot.name;
    }

    /**
     * Getter for the page size
     */
    private get plotsPageSize(): number {
        return this.$store.state.persist.plotsPageSize;
    }

    /**
     * Setter for the page size
     */
    private set plotsPageSize(value: number) {
        this.$store.commit("setPlotsPageSize", value);
    }
}
</script>
