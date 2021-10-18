<template>
    <v-card :flat="isInSidebar">
        <v-card-title v-if="!isInSidebar"> Configure Plot </v-card-title>
        <v-card-text>
            <v-form v-model="configurationValid">
                <div class="input-container">
                    <input-renderer
                        class="input-element"
                        v-if="executionsInput != undefined"
                        @currentValue="formOnChangeQueryDataset"
                        :formInput="executionsInput"
                    />
                    <input-renderer
                        class="input-element"
                        v-if="getNameInput != undefined"
                        @currentValue="nameInput = $event"
                        :formInput="getNameInput"
                    />
                    <input-renderer
                        class="input-element"
                        v-if="typeOfPlotOptions != undefined"
                        @currentValue="typeOfPlotInput = $event"
                        :formInput="typeOfPlotOptions"
                    />
                </div>
                <div class="input-container">
                    <div
                        v-for="input in visibleDefaultMetrics"
                        :key="input.name"
                        class="input-element"
                    >
                        <input-renderer
                            v-if="input != undefined"
                            @currentValue="formOnChange"
                            :formInput="input"
                        />
                    </div>
                </div>
                <div class="input-container">
                    <div
                        v-for="input in visibleOptional"
                        :key="input.name"
                        class="input-element"
                    >
                        <input-renderer
                            v-if="input != undefined"
                            @currentValue="formOnChange"
                            :formInput="input"
                        />
                    </div>
                </div>
                <div class="input-container">
                    <div
                        v-for="input in visibleOtherMetrics"
                        :key="input.name"
                        class="input-element"
                    >
                        <input-renderer
                            v-if="input != undefined"
                            @currentValue="formOnChange"
                            :formInput="input"
                        />
                    </div>
                </div>
                <div>
                    <div v-if="remainderConfigAlertVisible()">
                        <v-alert
                            type="info"
                            v-if="!remainderConfigInputAcceptedField"
                        >
                            Duplicate values have to be resolved before plot
                            creation.
                        </v-alert>
                        <v-alert
                            type="success"
                            v-if="remainderConfigInputAcceptedField"
                        >
                            Duplicate values have been resolved properly.
                        </v-alert>
                    </div>
                    <div class="input-container">
                        <input-renderer
                            class="input-element"
                            @currentValue="formOnChangeDuplicateResolver"
                            :formInput="duplicateResolvers"
                        />
                    </div>
                    <div v-if="duplicateResolvers.model === 'Remainder config'">
                        <div
                            v-for="(
                                remainderOptions, indexRemainderOption
                            ) in remainderOptionList"
                            :key="indexRemainderOption"
                        >
                            <v-divider
                                class="mb-5 remainder-config-divider"
                                v-if="indexRemainderOption != 0"
                            />
                            <div class="input-container">
                                <div
                                    v-for="(
                                        input, index
                                    ) in remainderOptions.option"
                                    :key="index"
                                    class="input-element"
                                >
                                    <input-renderer
                                        @currentValue="
                                            formOnChangeRemainderConfigValue(
                                                indexRemainderOption
                                            )
                                        "
                                        :formInput="input"
                                    />
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </v-form>
        </v-card-text>
        <v-card-actions>
            <v-spacer />
            <v-btn v-if="!isInSidebar" @click="$emit('cancel')" text>
                Cancel
            </v-btn>
            <v-btn
                color="primary"
                @click="validate"
                text
                :disabled="!remainderConfigAlertVisible()"
            >
                Validate
            </v-btn>
            <v-btn
                v-if="isInSidebar"
                color="primary"
                @click="compute(true)"
                text
                :disabled="computeDisabled"
            >
                Update plot
            </v-btn>
            <v-btn
                color="primary"
                @click="compute(false)"
                text
                :disabled="computeDisabled"
            >
                Add plot
            </v-btn>
        </v-card-actions>
    </v-card>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import * as FormInput from "../../data/FormInput";
import * as form from "./form";
import InputRenderer from "./InputRenderer.vue";
import * as api from "../../data/api";
import { PlotType } from "../../data/PlotType";
import { getAllPipelineExecutions, getDataFrame } from "../../api";
import {
    DataFrameEntry,
    DataFrameRow,
    toCases,
    DuplicateValueResolverResult,
    filterForSingleRemaindingConfig,
    filterForRemaindingConfigs,
    RemainderConfig,
} from "../../data/Plot";
import { FormType } from "@/data/FormType";

/**
 * Main component of the plots' form for the users input in Web UI.
 */
@Component({
    name: "ComputePlotForm",
    components: {
        InputRenderer,
    },
})
export default class ComputePlotForm extends Vue {
    // ----------------------Properties---------------------

    /**
     * Flag to specify if component is used in sidebar.
     */
    @Prop()
    isInSidebar!: boolean;

    /**
     * Plot used to load data from
     */
    @Prop({ default: null })
    initialPlot!: api.Plot;

    private dataFrame: api.DataFrame | null = null;

    private remainderConfigInputAcceptedField = false;
    /**
     * The initial data frame
     */
    private initialDataFrameData:
        | {
              [name: string]:
                  | string
                  | number
                  | boolean
                  | string[]
                  | number[]
                  | boolean[];
          }[]
        | null = null;

    private selectedFormInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: [],
    };

    private typeOfPlotInput: FormInput.IFormInput =
        FormInput.generateAutocomplete(
            "Type of Plot",
            Object.values(PlotType),
            true,
            true
        );

    private nameInput: FormInput.IFormInput = FormInput.generateTextField(
        "Name of Plot",
        true,
        true
    );

    private executions: api.PipelineExecutionStatus[] | null = null;

    /**
     * V-model of the form
     */
    private configurationValid = false;

    /**
     * Called on changes of initialPlot
     */
    @Watch("initialPlot")
    private async onInitialPlotChanged(): Promise<void> {
        if (this.isInSidebar && this.initialPlot != null) {
            if (this.executionsInput != undefined) {
                this.executionsInput.model = this.initialPlot.executionID;
                await this.formOnChangeQueryDataset(this.executionsInput);
            }
            this.typeOfPlotInput.model = this.initialPlot.type;
            this.nameInput.model = this.initialPlot.name;
            await this.$nextTick();
            for (const formInput of [
                ...this.formInputs.default,
                ...this.formInputs.otherMetrics,
                ...this.formInputs.optionals,
            ]) {
                formInput.model = this.initialPlot.data[formInput.name];
                this.formOnChange(formInput);
            }
            const duplicateValueResult =
                this.initialPlot.data["Duplicate value result"];
            this.duplicateResolvers.model = duplicateValueResult["type"];
            this.formOnChangeDuplicateResolver(this.duplicateResolvers);
            await this.$nextTick();
            if (
                duplicateValueResult["type"] == "Remainder config" &&
                this.remainderOptionList != null
            ) {
                const results = duplicateValueResult["result"];
                for (let i = 0; i < results.length; i++) {
                    const entries = (results[i]["entries"] as any[]).reduce(
                        (map, entry) => {
                            return map.set(entry["column"], entry["value"]);
                        },
                        new Map<string, any>()
                    );
                    const remainderOption = this.remainderOptionList[i];
                    if (remainderOption.option != null) {
                        for (const formInput of remainderOption.option) {
                            formInput.model =
                                entries.get(formInput.name) ?? null;
                        }
                    }
                    this.formOnChangeRemainderConfigValue(i);
                    await this.$nextTick();
                }
            }
        }
    }

    @Watch("optionalColumnChips")
    preFilter(): void {
        if (
            this.initialDataFrameData &&
            this.optionalColumn &&
            this.dataFrame &&
            this.optionalColumnChips.length != 0
        ) {
            let data: {
                [name: string]:
                    | string
                    | number
                    | boolean
                    | string[]
                    | number[]
                    | boolean[];
            }[] = [];
            for (const row of this.initialDataFrameData) {
                let passed = false;
                for (const chip of this.optionalColumnChips) {
                    if (row[this.optionalColumn] == chip) {
                        passed = true;
                    }
                }
                if (passed) {
                    data.push(row);
                }
            }
            this.dataFrame.data = data;
        }
        if (
            this.optionalColumnChips.length == 0 &&
            this.dataFrame &&
            this.initialDataFrameData
        ) {
            this.dataFrame.data = this.initialDataFrameData;
        }
    }
    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        const executions = ((await getAllPipelineExecutions()) ?? []).map(
            (execution) => ({
                ...execution,
            })
        );
        if (executions != undefined) {
            executions.filter((execution) => {
                if (execution.executionStatus != undefined) {
                    return execution.executionStatus == "Success";
                } else {
                    return false;
                }
            });
            this.executions = executions;

            this.executionsInput = FormInput.generateAutocomplete(
                "Execution ID",
                this.executions.map((execution) => {
                    return execution.id;
                }),
                true,
                true
            );
        }
    }

    private executionsInput: FormInput.IFormInput | null = null;

    private duplicateResolvers: FormInput.IFormInput =
        FormInput.generateAutocomplete(
            "Available duplicate resolvers",
            ["Remainder config", "Average"],
            true,
            true
        );

    private remainderOptionList: { option: FormInput.IFormInput[] | null }[] = [
        { option: null },
    ];

    /**
     * Adjust the form if the values change.
     *
     * @param input which value has changed
     */
    formOnChange(input: FormInput.IFormInput): void {
        this.remainderConfigInputAcceptedField = false;
        if (input.parent) {
            FormInput.changeChildVisibility(input, this.formInputs);
        }
    }

    /**
     * Adjust the form if the values change.
     *
     * @param input which value has changed
     */
    async formOnChangeQueryDataset(input: FormInput.IFormInput): Promise<void> {
        this.remainderConfigInputAcceptedField = false;
        if (this.executionsInput != undefined) {
            if (this.executionsInput.model != undefined) {
                let dataFrame = await getDataFrame(
                    this.executionsInput.model as any
                );
                if (dataFrame != undefined) {
                    this.initialDataFrameData = dataFrame.data;
                    this.dataFrame = dataFrame;
                }
            }
        }
    }

    /**
     * Adjust the duplicate form if the values change.
     *
     * @param input which value has changed
     */
    formOnChangeDuplicateResolver(input: FormInput.IFormInput): void {
        this.remainderConfigInputAcceptedField = false;
        if (input.model == "Remainder config") {
            this.calculateCurrentRemainderOptions(0);
        }
    }

    /**
     * Adjust the duplicate form if the values change.
     *
     * @param input which value has changed
     */
    formOnChangeRemainderConfigValue(indexRemainderOption: number): void {
        this.remainderConfigInputAcceptedField = false;
        this.calculateCurrentRemainderOptions(indexRemainderOption);
        this.spawnNewRemainderConfig();
    }

    /**
     * Changes the displayed form, depending on the selected type of plot.
     */
    @Watch("typeOfPlotOptions.model")
    selectFormType(): void {
        if (this.dataFrame != undefined) {
            if (this.typeOfPlotOptions.model == PlotType.LINE_CHART) {
                this.selectedFormInputs = form.getLineChartInputs(
                    this.dataFrame
                );
            } else if (this.typeOfPlotOptions.model == PlotType.BAR_CHART) {
                this.selectedFormInputs = form.getBarChart(this.dataFrame);
            } else if (this.typeOfPlotOptions.model == PlotType.SCATTER_PLOT) {
                this.selectedFormInputs = form.getScatterPlot(this.dataFrame);
            } else if (this.typeOfPlotOptions.model == PlotType.HEAT_MAP) {
                this.selectedFormInputs = form.getHeatMap(this.dataFrame);
            } else if (
                this.typeOfPlotOptions.model == PlotType.CONFUSION_MATRIX
            ) {
                this.selectedFormInputs = form.getConfusionMatrix(
                    this.dataFrame
                );
            } else {
                this.selectedFormInputs = {
                    default: [],
                    otherMetrics: [],
                    optionals: [],
                };
            }
        }
    }
    // -----------------------------------------------------

    // -------------Remainder-Config-Methods----------------
    /**
     * Calculates all options for specific remainder configs.
     * Collects all possible metric values.
     * @param keyColumns
     * @param metricColumns
     * @param remainderConfig
     * @returns
     */
    calculateRemainderOptions(
        currentValues: string[],
        dataFrame: api.DataFrame,
        keyColumns: string[],
        metricColumns: string[],
        remainderConfig: DataFrameEntry[]
    ): FormInput.IFormInput[] {
        dataFrame = filterForSingleRemaindingConfig(
            dataFrame,
            keyColumns,
            metricColumns,
            remainderConfig
        );

        let resultingInputRendererValues: {
            [name: string]: Set<
                string | number | boolean | string[] | number[] | boolean[]
            >;
        } = {};

        let columnsWithoutKeyColumns: string[] = [];

        for (const key in dataFrame.data[0]) {
            if (!keyColumns.includes(key) && !metricColumns.includes(key)) {
                columnsWithoutKeyColumns.push(key);
            }
        }

        for (const column of columnsWithoutKeyColumns) {
            resultingInputRendererValues[column] = new Set();
        }

        let dataFrameCaseData: Map<string, DataFrameRow[]> = toCases(
            dataFrame,
            keyColumns
        );
        dataFrameCaseData = new Map(
            [...dataFrameCaseData].filter(([key, value]) => value.length > 1)
        );

        dataFrame.data = dataFrame.data.filter((data) => {
            let anyCaseMatches = false;
            for (const [key, value] of dataFrameCaseData) {
                let allValuesMatch = true;
                for (const keyColumn of keyColumns) {
                    let columnValue = value[0].entries[keyColumn].value;
                    if (data[keyColumn] != columnValue) {
                        allValuesMatch = false;
                    }
                }
                anyCaseMatches = anyCaseMatches || allValuesMatch;
            }
            return anyCaseMatches;
        });

        for (const entry of dataFrame.data) {
            for (const column of columnsWithoutKeyColumns) {
                resultingInputRendererValues[column].add(entry[column]);
            }
        }

        return this.convertInputRendererValuesToFormInput(
            currentValues,
            resultingInputRendererValues
        );
    }

    /**
     * Converts input renderer values to a IFormInput.
     * @params inputRendererValues
     * @returns
     */
    convertInputRendererValuesToFormInput(
        currentValues: string[],
        inputRendererValues: {
            [name: string]: Set<
                string | number | boolean | string[] | number[] | boolean[]
            >;
        }
    ): FormInput.IFormInput[] {
        let remainderParameters: FormInput.IFormInput[] = [];
        for (const inputRendererValue in inputRendererValues) {
            let inputRendererValueList = Array.from(
                inputRendererValues[inputRendererValue]
            );
            inputRendererValueList = inputRendererValueList.filter(
                (element) => element != undefined
            );

            remainderParameters.push(
                FormInput.generateAutocomplete(
                    inputRendererValue,
                    inputRendererValueList,
                    true,
                    false
                )
            );
        }

        let i = 0;
        for (const value of currentValues) {
            const currentRemainderParameter = remainderParameters[i];
            if (currentRemainderParameter != undefined) {
                if (currentRemainderParameter.items != undefined) {
                    if (value != undefined) {
                        currentRemainderParameter.items.push(value);
                    }
                }
                currentRemainderParameter.model = value;
            }
            i++;
        }

        return remainderParameters;
    }

    /**
     * Extracts the RemainderConfig from a remainderOption.
     * @param remainderOption the remainderOption with the informations for the RemainderConfig.
     * @returns the entries of the RemainderConfig
     */
    private remainderConfigFromRemainderOptions(
        remainderOption: FormInput.IFormInput[] | null
    ): DataFrameEntry[] {
        let remainderConfig: DataFrameEntry[] = [];
        if (remainderOption != undefined && remainderOption != null) {
            for (const data of remainderOption) {
                if (data.model !== "" && data.model != undefined) {
                    remainderConfig.push({
                        column: data.name,
                        value: data.model,
                    });
                }
            }
        }
        return remainderConfig;
    }

    /**
     * Updates the remainder option with index indexRemainderOption of the remainderOptionList.
     * @param indexRemainderOption the index of the remainder option.
     */
    compute(isUpdate: boolean): void {
        let plotInput: api.PlotInput = {
            name: this.plotName,
            executionID: String(this.executionsInput?.model) ?? "",
            type: String(this.typeOfPlotInput.model),
            data: this.getFormData(),
        };
        if (this.isFormComplete() && this.remainderConfigInputAcceptedField) {
            if (isUpdate) {
                this.$emit("update", plotInput);
            } else {
                this.$emit("compute", plotInput);
            }
            this.clearInputs();
        } else {
            this.$notifications.showError(
                "Cannot compute: remainder config not accepted"
            );
        }
    }

    private clearInputs(): void {
        if (this.executionsInput) {
            this.executionsInput.model = null;
        }
        if (this.getNameInput) {
            this.getNameInput.model = null;
        }
        if (this.typeOfPlotOptions) {
            this.typeOfPlotOptions.model = null;
        }
        for (let default_ of this.formInputs.default) {
            default_.model = null;
        }

        for (let otherMetrics_ of this.formInputs.otherMetrics) {
            otherMetrics_.model = null;
        }

        for (let optionals_ of this.formInputs.optionals) {
            if (optionals_.type == FormType.AUTOCOMPLETE_CHIPS) {
                optionals_.model = [];
            } else {
                optionals_.model = null;
            }
        }

        this.duplicateResolvers.model = null;

        this.remainderOptionList = [this.remainderOptionList[0]];
        if (this.remainderOptionList[0].option) {
            for (let remainderOpt of this.remainderOptionList[0].option) {
                remainderOpt.model = null;
            }
        }
        this.remainderConfigInputAcceptedField = false;
    }

    validate(): void {
        this.remainderConfigInputAccepted();
    }

    calculateCurrentRemainderOptions(indexRemainderOption: number): void {
        const keyColumns: string[] = this.keyColumns;
        const metricColumns: string[] = this.metricColumns;

        if (this.dataFrame != undefined) {
            let currentDataFrame = this.dataFrame;
            currentDataFrame = filterForRemaindingConfigs(
                this.dataFrame,
                keyColumns,
                metricColumns,
                this.previousRemainderConfigs
            );

            const remainderConfig = this.remainderConfigFromRemainderOptions(
                this.remainderOptionList[this.remainderOptionList.length - 1]
                    .option
            );
            currentDataFrame = filterForSingleRemaindingConfig(
                currentDataFrame,
                keyColumns,
                metricColumns,
                remainderConfig
            );

            let currentValues: string[] = [];
            const rem = this.remainderOptionList[indexRemainderOption].option;
            if (rem != undefined) {
                currentValues = rem.map((input) => input.model as any);
            }

            const remainderOptions: FormInput.IFormInput[] =
                this.calculateRemainderOptions(
                    currentValues,
                    currentDataFrame,
                    keyColumns,
                    metricColumns,
                    remainderConfig
                );
            this.remainderOptionList[indexRemainderOption].option =
                remainderOptions;
        }
    }

    // -----------------------------------------------------

    // ----------------------Getter-------------------------

    private get computeDisabled(): boolean {
        if (this.configurationValid) {
            return false;
        } else {
            if (this.remainderConfigAlertVisible()) {
                if (!this.remainderConfigInputAcceptedField) {
                    return false;
                }
            }
            return true;
        }
    }
    /**
     * Getter for the available form inputs and controls.
     *
     * @returns the default list and the list of other metrics
     *          with the form inputs available for the current
     *          selected type of plot
     */
    get formInputs(): {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } {
        return this.selectedFormInputs;
    }

    /**
     * Getter for the available types of plots.
     *
     * @returns the IFormInput with type of plot
     */
    get typeOfPlotOptions(): FormInput.IFormInput {
        return this.typeOfPlotInput;
    }

    /**
     * Checks, whether a new RemainderConfig is necessary and if yes, pushes a new RemainderOption to the RemainderOptionList.
     */
    private spawnNewRemainderConfig(): void {
        const keyColumns: string[] = this.keyColumns;
        const metricColumns: string[] = this.metricColumns;
        if (this.dataFrame != undefined) {
            let currentDataFrame = this.dataFrame;
            const previousRemainderConfigs: RemainderConfig[] =
                this.previousRemainderConfigs;
            if (previousRemainderConfigs.length != 0) {
                currentDataFrame = filterForRemaindingConfigs(
                    this.dataFrame,
                    keyColumns,
                    metricColumns,
                    previousRemainderConfigs
                );
            }
            const remainderConfig = this.remainderConfigFromRemainderOptions(
                this.remainderOptionList[this.remainderOptionList.length - 1]
                    .option
            );
            currentDataFrame = filterForSingleRemaindingConfig(
                currentDataFrame,
                keyColumns,
                metricColumns,
                remainderConfig
            );
            const cases = toCases(currentDataFrame, keyColumns);
            let singleFinishedMaybeSpawnNew = true;
            for (const [key, value] of cases) {
                if (value.length > 1) {
                    singleFinishedMaybeSpawnNew = false;
                }
            }
            if (singleFinishedMaybeSpawnNew) {
                let spawnNew = false;

                const allCurrentDataFrame = filterForRemaindingConfigs(
                    this.dataFrame,
                    keyColumns,
                    metricColumns,
                    this.currentRemainderConfigs
                );
                const casesAll = toCases(allCurrentDataFrame, keyColumns);
                for (const [key, value] of casesAll) {
                    if (value.length > 1) {
                        spawnNew = true;
                    }
                }
                if (spawnNew) {
                    this.remainderOptionList.push({ option: null });
                    this.calculateCurrentRemainderOptions(
                        this.remainderOptionList.length - 1
                    );
                }
            }
        }
    }

    /**
     * Getter for the name input text field.
     *
     * @returns the IFormInput for the name input
     */
    get getNameInput(): FormInput.IFormInput {
        return this.nameInput;
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleOtherMetrics(): FormInput.IFormInput[] {
        return this.formInputs.otherMetrics.filter(
            (input) => input.visible == true
        );
    }

    get visibleOptional(): FormInput.IFormInput[] {
        return this.formInputs.optionals.filter(
            (input) => input.visible == true
        );
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleDefaultMetrics(): FormInput.IFormInput[] {
        return this.formInputs.default.filter((input) => input.visible == true);
    }

    /**
     * Checks if the form is complete.
     */
    isFormComplete(): boolean {
        let complete = true;

        for (let key of Object.keys(this.getFormData())) {
            if (
                this.getFormData()[key] == undefined ||
                this.getFormData()[key] == ""
            ) {
                if (
                    key != this.getFormData()["Duplicate value result"] &&
                    key != "Other config"
                ) {
                    complete = false;
                }
            }
        }

        return complete;
    }

    /**
     * Gets the plot name
     */
    get plotName(): string {
        return this.getNameInput.model?.toString()?.replaceAll(/\s/g, "") ?? "";
    }

    /**
     * Getter for the filled in data in the form.
     *
     * @returns a map of all filled in data in the form
     */
    getFormData(): { [name: string]: any } {
        const formData: { [name: string]: any } = {};

        const executionsInput = this.executionsInput;
        if (executionsInput != null) {
            formData[executionsInput.name] = executionsInput.model;
        }
        formData[this.getNameInput.name] = this.plotName;
        formData[this.typeOfPlotOptions.name] = this.typeOfPlotOptions.model;

        for (const data of this.formInputs.default) {
            if (data.visible) {
                formData[data.name] = data.model;
            }
        }

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                formData[data.name] = data.model;
            }
        }

        for (const data of this.formInputs.optionals) {
            if (data.visible) {
                formData[data.name] = data.model;
            }
        }

        const duplicateValueResult = this.getDuplicateValueResult();
        formData["Duplicate value result"] = duplicateValueResult;
        if (this.optionalColumn) {
            formData[this.optionalColumn] = this.optionalColumnChips;
        }

        return formData;
    }

    /**
     * Get user input duplicate resolver values.
     *
     * @returns the duplicate resolver result.
     */
    getDuplicateValueResult(): DuplicateValueResolverResult {
        var result: any[] = [];
        if (this.duplicateResolvers.model == "Remainder config") {
            for (const remainderOption of this.remainderOptionList) {
                const remConfig: RemainderConfig = {
                    entries: this.remainderConfigFromRemainderOptions(
                        remainderOption.option
                    ),
                };
                result.push(remConfig);
            }
        }
        return new DuplicateValueResolverResult(
            this.duplicateResolvers.model as any,
            result as any
        );
    }
    /**
     * Getter for the metric columns
     */
    private get metricColumns(): string[] {
        let metricColumns: string[] = [];

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                metricColumns.push(data.model as any);
            }
        }
        return metricColumns;
    }

    private get currentRemainderConfigs(): RemainderConfig[] {
        let currentRemainderConfigs: RemainderConfig[] = [];
        for (const remainderOptions of this.remainderOptionList) {
            const remainderConfig = this.remainderConfigFromRemainderOptions(
                remainderOptions.option
            );
            currentRemainderConfigs.push({ entries: remainderConfig });
        }
        return currentRemainderConfigs;
    }

    /**
     * Getter for all previously configured remainder configs
     */
    private get previousRemainderConfigs(): RemainderConfig[] {
        let previousRemainderConfigs: RemainderConfig[] = [];
        for (let i = 0; i < this.remainderOptionList.length - 1; i++) {
            const remainderConfig = this.remainderConfigFromRemainderOptions(
                this.remainderOptionList[i].option
            );
            previousRemainderConfigs.push({ entries: remainderConfig });
        }
        return previousRemainderConfigs;
    }

    /**
     * GETKEY
     * Getter for the key columns
     */
    private get keyColumns(): string[] {
        let keyColumns: string[] = [];
        for (const data of this.formInputs.default) {
            if (data.visible && data.type) {
                keyColumns.push(data.model as any);
            }
        }
        for (const data of this.formInputs.optionals) {
            if (
                data.visible &&
                data.type != FormType.AUTOCOMPLETE_CHIPS &&
                data.model
            ) {
                keyColumns.push(data.model as any);
            }
        }
        return keyColumns;
    }

    private get optionalColumn(): string | null {
        let optColumn: string | null = null;
        for (const data of this.formInputs.optionals) {
            if (data.visible && data.type != FormType.AUTOCOMPLETE_CHIPS) {
                optColumn = data.model as any;
            }
        }
        return optColumn;
    }

    private get optionalColumnChips(): (
        | string
        | number
        | boolean
        | string[]
        | number[]
        | boolean[]
    )[] {
        let columnChips: (
            | string
            | number
            | boolean
            | string[]
            | number[]
            | boolean[]
        )[] = [];
        for (const data of this.formInputs.optionals) {
            if (data.visible && data.type == FormType.AUTOCOMPLETE_CHIPS) {
                const modelList = data.model as any;
                for (const val of modelList) {
                    if (val) columnChips.push(val as any);
                }
            }
        }
        return columnChips;
    }

    /**
     * Getter, whether the remainder Configs result in a specification such that the data frame is resolved uniquely for
     */
    remainderConfigInputAccepted(): void {
        let isAccepted = true;
        const keyColumns = this.keyColumns;
        const metricColumns: string[] = this.metricColumns;
        const currentRemainderConfigs: RemainderConfig[] =
            this.currentRemainderConfigs;
        let filteredDataFrame: api.DataFrame | null = this.dataFrame;
        if (this.dataFrame != undefined) {
            filteredDataFrame = filterForRemaindingConfigs(
                this.dataFrame,
                keyColumns,
                metricColumns,
                currentRemainderConfigs
            );
        }
        if (filteredDataFrame != undefined && this.dataFrame != undefined) {
            const cases = toCases(filteredDataFrame, keyColumns);
            for (const [key, value] of cases) {
                if (value.length > 1) {
                    isAccepted = false;
                }
            }
        } else {
            isAccepted = false;
        }
        this.remainderConfigInputAcceptedField = isAccepted;
    }

    /**
     * Checks if config alert should be shown to user.
     */
    remainderConfigAlertVisible(): boolean {
        for (const defaults of this.formInputs.default) {
            if (!defaults.model) {
                return false;
            }
        }
        for (const otherMetric of this.formInputs.otherMetrics) {
            if (!otherMetric.model) {
                return false;
            }
        }
        if (!this.executionsInput?.model) {
            return false;
        }
        if (!this.typeOfPlotOptions.model) {
            return false;
        }
        return true;
    }
}
</script>
<style scoped>
.input-container {
    display: flex;
    align-items: center;
    width: 100%;
    overflow: hidden;
    flex-wrap: wrap;
    gap: 12px;
}
.input-element {
    flex: 1 0 300px;
}
.remainder-config-divider {
    border-color: var(--v-primary-base);
    border-width: medium 0 0 0;
}
</style>